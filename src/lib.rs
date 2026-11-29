//! Ztones (GT New Horizons' Ztones-Unofficial, MIT, after riciJak's Ztones) for Sunrise's mod API.
//!
//! The blocks and items are content files (`tools/make_content.py`); this code adds what they can't say:
//! - `tools.rs`: the Ofanix (cobblestone, the pocket crafting table), Terrain Eater (torches), Totem Tool (ore to its
//!   block), Splat Axe (slimes die at a hit), the Booster's speed-up and Garden Soil's "every plant grows here";
//! - `cycle.rs`: Ctrl + mouse wheel cycles the held stone's variant (`ZtoneCycleMessage`), told to the server;
//! - `craft.rs`: the Ofanix's crafting table (`ContainerOfanix`), and the Ofanix variant recipes the mirrored
//!   (a recipe kind of its own: 26.3 would match the shapes mirrored, 1.7.10 never did);
//! - the tooltips (`ZtoneGenericItemBlock.addInformation` and the items').

mod craft;
mod cycle;
mod generated;
mod tools;

use generated::{TYPES, VARIANTS};
use mod_api::*;
use std::sync::Arc;

pub(crate) const NS: &str = "ztones";

#[derive(Default)]
struct Mod;

/// The decorative stones' items (`ZtoneGenericItemBlock`): the two tooltip lines.
pub(crate) struct Ztone;
/// Aurora and Garden Soil (`SimpleItemBlock`): the no-spawn line.
pub(crate) struct Simple;
/// Garden Soil: every plant grows on it.
pub(crate) struct CleanDirt;
/// The Booster.
pub(crate) struct Booster;
/// The tools, each by its id.
pub(crate) struct Tool(pub(crate) &'static str);
/// The Ofanix's crafting menu.
pub(crate) struct OfanixMenu;

/// Is `id` one of the 576 decorative stones (`<type>_<n>`)? Its type and variant.
pub(crate) fn ztone_of(id: &str) -> Option<(&'static str, usize)> {
    let rest = id.strip_prefix("ztones:")?;
    let (kind, n) = rest.rsplit_once('_')?;
    let n: usize = n.parse().ok().filter(|n| *n < VARIANTS)?;
    TYPES.iter().find(|t| **t == kind).map(|t| (*t, n))
}

/// What `player` holds in `hand`.
pub(crate) fn held(host: &mut dyn ServerHost, player: u128, hand: Hand) -> Option<ItemStack> {
    ItemPlace::PlayerHand { player, hand }.with_stack(host, |s| s.project()).flatten()
}

pub(crate) fn id_of(host: &dyn Host, stack: &ItemStack) -> String {
    stack.item().id(host).unwrap_or_default().to_owned()
}

fn grey(host: &dyn ClientHost, key: &str, args: Vec<Text>, italic: bool) -> (Text, u32) {
    let _ = host;
    let mut text = Text::translate(key, args);
    text.style.italic = italic.then_some(true);
    (text, 0xFF_AAAAAA)
}

#[mod_api::sunrise_mod]
impl Hooks for Mod {
    fn register(&self, r: &mut dyn Registrar, _cx: &RegistrationContext) {
        for kind in TYPES {
            for n in 0..VARIANTS {
                let item = r.item_key(&format!("{NS}:{kind}_{n}"));
                r.item_part(item, Ztone);
            }
        }
        for id in ["aurora", "clean_dirt"] {
            let item = r.item_key(&format!("{NS}:{id}"));
            r.item_part(item, Simple);
        }
        let dirt = r.block_key(&format!("{NS}:clean_dirt"));
        r.block_part(dirt, CleanDirt);
        let booster = r.block_key(&format!("{NS}:booster"));
        r.block_part(booster, Booster);
        for id in tools::TOOLS {
            let item = r.item_key(&format!("{NS}:{id}"));
            r.item_part(item, Tool(id));
        }
        let _ = tools::PORTAL.set(r.particle_key("minecraft:portal"));
        cycle::register(r);
        craft::set_keys(r);
        r.register_crafting_recipe_serializer("ztones:ofanix_variant", craft::OfanixVariant);
        r.menu_part(craft::MENU, OfanixMenu);
        let _ = r.register_menu_screen(craft::MENU, Arc::new(craft::screen));
    }

    fn mouse_scrolling(&self, host: &mut dyn ClientHost, event: &mut MouseScrollingEvent) -> Flow {
        if cycle::scrolled(host, event.scroll[1]) { Flow::Cancel } else { Flow::Continue }
    }

    fn level_tick_post(&self, host: HostSide, _event: &mut LevelTickPostEvent) {
        if let HostSide::Server(host) = host {
            tools::booster_tick(host);
        }
    }

}

#[mod_api::sunrise_part]
impl ItemPart for Ztone {
    fn tooltip(&self, host: &dyn ClientHost, event: &mut TooltipEvent<'_, '_>) {
        let key = cycle::key_name(host);
        let (line, colour) = grey(host, "tooltip.ztones.variant_cycling", vec![key], false);
        let _ = event.lines.push((line, colour));
        let (line, colour) = grey(host, "tooltip.ztones.no_spawn", Vec::new(), true);
        let _ = event.lines.push((line, colour));
    }
}

#[mod_api::sunrise_part]
impl ItemPart for Simple {
    fn tooltip(&self, host: &dyn ClientHost, event: &mut TooltipEvent<'_, '_>) {
        let (line, colour) = grey(host, "tooltip.ztones.no_spawn", Vec::new(), true);
        let _ = event.lines.push((line, colour));
    }
}

#[mod_api::sunrise_part]
impl BlockPart for CleanDirt {
    /// `CleanDirtBlock.canSustainPlant`: true for every plant.
    fn can_sustain_plant(&self, _level: LevelSide, _event: &mut CanSustainPlantEvent) -> Option<bool> {
        Some(true)
    }
}

#[mod_api::sunrise_part]
impl BlockPart for Booster {
    /// `BoosterBlock.onEntityCollidedWithBlock`: a player is kept for the level's tick (the sweep can't write).
    fn entity_inside(&self, _level: &mut dyn LevelRandomHost, event: &mut EntityInsideEvent<'_>) {
        if event.kind == "minecraft:player" {
            tools::booster_touch(event.dimension, event.entity);
        }
    }
}

#[mod_api::sunrise_part]
impl ItemPart for Tool {
    fn use_on(&self, side: HostSide, event: &mut UseOnEvent<'_>) -> Option<InteractionResult> {
        tools::use_on(self.0, side, event)
    }

    fn use_item(&self, side: HostSide, event: &mut UseItemEvent<'_>) -> Option<InteractionResult> {
        if self.0 == "ofanix" { craft::use_item(side, event) } else { None }
    }

    fn on_left_click_entity(&self, host: &mut dyn ServerHost, event: &mut OnLeftClickEntityEvent<'_>) -> Flow {
        if self.0 == "splat_axe" {
            tools::splat(host, event.entity, event.kind);
        }
        Flow::Continue
    }

    fn tooltip(&self, host: &dyn ClientHost, event: &mut TooltipEvent<'_, '_>) {
        for line in tools::tooltip(host, self.0) {
            let _ = event.lines.push(line);
        }
    }
}

#[mod_api::sunrise_part]
impl MenuPart for OfanixMenu {
    fn menu_slot_changed(&self, host: &mut dyn ServerHost, event: &mut MenuSlotChangedEvent<'_>) {
        craft::slots_changed(host, event);
    }

    fn menu_slot_take(&self, event: &mut MenuSlotTakeEvent<'_>) {
        craft::taken(event);
    }
}

#[cfg(test)]
mod tests {
    #[test]
    fn stone_ids() {
        assert_eq!(super::ztone_of("ztones:tile_15"), Some(("tile", 15)));
        assert_eq!(super::ztone_of("ztones:glaxx_0"), Some(("glaxx", 0)));
        assert_eq!(super::ztone_of("ztones:flat_lamp"), None);
        assert_eq!(super::ztone_of("minecraft:stone_1"), None);
        assert_eq!(super::tools::totem_target("minecraft:iron_ore"), Some("minecraft:iron_block"));
        assert_eq!(super::tools::totem_target("ztones:clean_dirt"), Some("minecraft:dirt"));
    }
}
