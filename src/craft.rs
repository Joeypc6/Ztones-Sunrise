//! The Ofanix's crafting table (`ContainerOfanix`, a `ContainerWorkbench` that stays valid anywhere, drawn as
//! `GuiCrafting`), and the Ofanix variant recipes.
//!
//! The menu is a blockless mod menu of ten slots it owns, laid out as vanilla's crafting menu: the result in slot 0,
//! the 3x3 grid in slots 1 to 9. A change in the grid asks the game's own crafting recipes for the result
//! (`Level::recipe_for`, `minecraft:crafting`); taking the result uses up one of each input and leaves its remainder
//! (a bucket, the Ofanix itself). Closing gives the grid back to the player (the game's own close rule for owned
//! slots with a result).

use crate::NS;
use mod_api::*;

pub(crate) const MENU: &str = "ztones:crafting";
const GRID: usize = 9;
const RESULT: usize = 0;

fn here(host: &dyn Host) -> Option<LevelRef> {
    host.level(host.dimension())
}

/// OfanixItem.onItemRightClick: sneaking, it opens the crafting table (`openGui(OFANIX_GUI_ID)`). No opening hand: the
/// menu stays open when the Ofanix goes into the grid (`ContainerOfanix.canInteractWith` is always true).
pub(crate) fn use_item(side: HostSide, event: &mut UseItemEvent<'_>) -> Option<InteractionResult> {
    let host: &dyn Host = match &side {
        HostSide::Server(h) => &**h,
        HostSide::Client(h) => &**h,
    };
    let sneaking = host.player(event.player).is_some_and(|p| p.entity().is_shift_key_down(host).unwrap_or(false));
    if !sneaking {
        return None;
    }
    let HostSide::Server(host) = side else { return Some(InteractionResult::Success) };
    let player = host.player(event.player)?;
    let menu = host.menu_keys().into_iter().find(|&k| k.id(&*host).is_some_and(|id| id == MENU))?;
    let request = ModMenuOpen::new(menu, Text::translate("container.crafting", Vec::new()));
    let _ = player.open_mod_menu(host, request);
    Some(InteractionResult::Success)
}

fn grid_of(context: &MenuSlotContext<'_>) -> Vec<Option<ItemStack>> {
    (1..=GRID).map(|i| context.slot(MenuContainer::Main, i)).collect()
}

fn find(host: &dyn Host, grid: Vec<Option<ItemStack>>) -> Option<RecipeMatch> {
    if grid.iter().all(Option::is_none) {
        return None;
    }
    let level = here(host)?;
    let crafting = Identifier::parse("minecraft:crafting").ok()?;
    level.recipe_for(host, &crafting, &RecipeInput::Crafting { width: 3, height: 3, slots: grid }).ok().flatten()
}

/// `ContainerWorkbench.onCraftMatrixChanged`: the result follows the grid.
pub(crate) fn slots_changed(host: &mut dyn ServerHost, event: &mut MenuSlotChangedEvent<'_>) {
    if event.menu != MENU {
        return;
    }
    let output = find(&*host, grid_of(event.context)).map(|m| m.output);
    event.outputs.push(MenuSlotWrite::new(MenuContainer::Main, RESULT, output));
}

/// `SlotCrafting.onPickupFromSlot`: one of each input used, its remainder left where it was (or given to the player
/// when that slot still holds something).
pub(crate) fn taken(event: &mut MenuSlotTakeEvent<'_>) {
    if event.menu != MENU || event.slot != RESULT {
        return;
    }
    let player = event.player;
    let mut leftover: Vec<ItemStack> = Vec::new();
    let _: Result<(), TransactionError<()>> = event.subject.transaction(|scope, tx| {
        let host = scope.host();
        let menu = host.player(player).and_then(|p| p.container_menu(&*host)).ok_or(())?;
        let grid: Vec<Option<ItemStack>> = (1..=GRID).map(|i| menu.slot(&*host, i).flatten()).collect();
        let remainders = find(&*host, grid.clone()).map(|m| m.remainders).unwrap_or_default();
        for (i, input) in grid.iter().enumerate() {
            let Some(input) = input else { continue };
            let place = ItemPlace::MenuSlot { menu, slot: i + 1 };
            let _ = place.extract(host, tx, &ItemResource::of(input), 1);
            let Some(rest) = remainders.get(i).cloned().flatten() else { continue };
            let resource = ItemResource::of(&rest);
            let put = if input.count() == 1 { place.insert(host, tx, &resource, rest.count()).unwrap_or(0) } else { 0 };
            if put < rest.count() {
                let mut more = rest.clone();
                let _ = more.set_count(rest.count() - put);
                leftover.push(more);
            }
        }
        Ok(())
    });
    // InventoryPlayer.addItemStackToInventory, else dropped at the player.
    let host = event.subject.host();
    for stack in leftover {
        if let Some(p) = host.player(player) {
            let _ = p.give_stack(host, stack);
        }
    }
}

// ---- The Ofanix variant recipes (registerOfanixRecipes)

/// Where the stone lies against the Ofanix (rows down, columns right) for each variant, from the 1.7.10 shapes: an
/// Ofanix at the top left (variants 0 to 7) or the bottom right (8 to 15) of the grid. As 26.3's shaped recipes,
/// the empty rows and columns around don't count, but unlike them a shape is never matched mirrored.
pub(crate) const OFFSETS: [(i32, i32); 16] = [
    (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2),
    (-2, -2), (-2, -1), (-2, 0), (-1, -2), (-1, -1), (-1, 0), (0, -2), (0, -1),
];

pub(crate) fn variant_for(offset: (i32, i32)) -> Option<usize> {
    OFFSETS.iter().position(|o| *o == offset)
}

/// The item keys of the Ofanix and of each stone variant, looked up once.
struct Keys {
    ofanix: ItemKey,
    stones: std::collections::HashMap<ItemKey, (usize, usize)>,
    by_variant: Vec<Vec<ItemKey>>,
}

static KEYS: std::sync::OnceLock<Keys> = std::sync::OnceLock::new();

/// The keys, from `register` (the registrar's keys stand for the items for the whole session).
pub(crate) fn set_keys(r: &mut dyn Registrar) {
    let ofanix = r.item_key(&format!("{NS}:ofanix"));
    let mut stones = std::collections::HashMap::new();
    let mut by_variant = Vec::new();
    for (t, kind) in crate::TYPES.iter().enumerate() {
        let mut row = Vec::new();
        for n in 0..crate::VARIANTS {
            let key = r.item_key(&format!("{NS}:{kind}_{n}"));
            stones.insert(key, (t, n));
            row.push(key);
        }
        by_variant.push(row);
    }
    let _ = KEYS.set(Keys { ofanix, stones, by_variant });
}

fn keys() -> Option<&'static Keys> {
    KEYS.get()
}

/// The grid's Ofanix and single stone: the stone's type and the variant they make, or None.
fn ofanix_match(grid: &CraftingGrid) -> Option<ItemKey> {
    let k = keys()?;
    let w = grid.width as i32;
    let (mut o, mut x) = (None, None);
    for (i, cell) in grid.cells.iter().enumerate() {
        let Some(stack) = cell else { continue };
        let at = (i as i32 / w, i as i32 % w);
        if stack.item() == k.ofanix && o.is_none() {
            o = Some(at);
        } else if let Some(&(t, _)) = k.stones.get(&stack.item()).filter(|_| x.is_none()) {
            x = Some((at, t));
        } else {
            return None;
        }
    }
    let (o, (x, t)) = (o?, x?);
    let n = variant_for((x.0 - o.0, x.1 - o.1))?;
    Some(k.by_variant[t][n])
}

pub(crate) struct OfanixVariant;

impl CraftingRecipeKind for OfanixVariant {
    type Value = ();

    fn decode(&self, _json: &str) -> Result<(), String> {
        Ok(())
    }

    fn write(&self, _value: &()) -> Result<String, String> {
        Ok("{}".to_owned())
    }

    fn matches(&self, _context: &dyn LoopContext, _value: &(), grid: CraftingGrid) -> bool {
        ofanix_match(&grid).is_some()
    }

    fn assemble(&self, _context: &dyn LoopContext, _value: &(), grid: CraftingGrid) -> Option<ItemStack> {
        ItemStack::new(ofanix_match(&grid)?, 1)
    }
}

// ---- The screen (GuiCrafting)

const SLOTS: [[f32; 2]; 10] = [
    [124.0, 35.0],
    [30.0, 17.0], [48.0, 17.0], [66.0, 17.0],
    [30.0, 35.0], [48.0, 35.0], [66.0, 35.0],
    [30.0, 53.0], [48.0, 53.0], [66.0, 53.0],
];

pub(crate) fn screen(_host: &dyn ClientHost, _open: MenuScreenOpen<'_>) -> Option<MenuScreen> {
    let layout = MenuScreenLayout {
        width: 176.0,
        height: 166.0,
        slots: SLOTS.iter().map(|p| Some(ScreenSlot { position: *p, no_item_icon: None })).collect(),
        inventory_x: 8.0,
        inventory_y: 84.0,
        own_labels: true,
        own_background: true,
        ..MenuScreenLayout::default()
    };
    Some(MenuScreen::new(layout).with_draw(|host, frame, draw| {
        let [x, y] = frame.origin;
        draw.sprite("minecraft:gui/container/crafting_table", [0.0, 0.0, 176.0, 166.0], [x, y, 176.0, 166.0], None);
        let title = host.translate("container.crafting").unwrap_or_else(|| "Crafting".to_owned());
        draw.text(&title, [x + 28.0, y + 6.0], 0xFF40_4040, false);
        let inventory = host.translate("container.inventory").unwrap_or_else(|| "Inventory".to_owned());
        draw.text(&inventory, [x + 8.0, y + 72.0], 0xFF40_4040, false);
    }))
}

#[cfg(test)]
mod tests {
    use super::{OFFSETS, variant_for};

    #[test]
    fn every_variant_has_its_own_offset_and_no_mirror_clash() {
        for (n, o) in OFFSETS.iter().enumerate() {
            assert_eq!(variant_for(*o), Some(n));
        }
        // 1.7.10's shapes: variant 0 is "ox", variant 15 "xo"; both stay apart without mirroring.
        assert_eq!(variant_for((0, 1)), Some(0));
        assert_eq!(variant_for((0, -1)), Some(15));
        assert_eq!(variant_for((0, 3)), None);
    }
}
