//! The tools' right clicks and hits, the Booster and the tooltips.

use crate::{NS, id_of};
use mod_api::*;
use std::sync::Mutex;

/// The items with code, by id.
pub(crate) const TOOLS: [&str; 5] = ["ofanix", "terrain_eater", "totem_tool", "splat_axe", "hunger_pill"];

/// TotemToolItem.replacements (with 26.3's deepslate ores, the same ores).
const TOTEM: [(&str, &str); 19] = [
    ("minecraft:grass_block", "ztones:clean_dirt"),
    ("minecraft:dirt", "ztones:clean_dirt"),
    ("ztones:clean_dirt", "minecraft:dirt"),
    ("minecraft:coal_ore", "minecraft:coal_block"),
    ("minecraft:deepslate_coal_ore", "minecraft:coal_block"),
    ("minecraft:iron_ore", "minecraft:iron_block"),
    ("minecraft:deepslate_iron_ore", "minecraft:iron_block"),
    ("minecraft:gold_ore", "minecraft:gold_block"),
    ("minecraft:deepslate_gold_ore", "minecraft:gold_block"),
    ("minecraft:redstone_ore", "minecraft:redstone_block"),
    ("minecraft:deepslate_redstone_ore", "minecraft:redstone_block"),
    ("minecraft:lapis_ore", "minecraft:lapis_block"),
    ("minecraft:deepslate_lapis_ore", "minecraft:lapis_block"),
    ("minecraft:diamond_ore", "minecraft:diamond_block"),
    ("minecraft:deepslate_diamond_ore", "minecraft:diamond_block"),
    ("minecraft:emerald_ore", "minecraft:emerald_block"),
    ("minecraft:deepslate_emerald_ore", "minecraft:emerald_block"),
    ("minecraft:nether_quartz_ore", "minecraft:quartz_block"),
    ("minecraft:nether_gold_ore", "minecraft:gold_block"),
];

pub(crate) fn totem_target(block: &str) -> Option<&'static str> {
    TOTEM.iter().find(|(from, _)| *from == block).map(|(_, to)| *to)
}

fn here(host: &dyn Host) -> Option<LevelRef> {
    host.level(host.dimension())
}

fn centre(p: [i32; 3]) -> [f64; 3] {
    [f64::from(p[0]) + 0.5, f64::from(p[1]) + 0.5, f64::from(p[2]) + 0.5]
}

fn add(a: [i32; 3], b: [i32; 3]) -> [i32; 3] {
    [a[0] + b[0], a[1] + b[1], a[2] + b[2]]
}

/// `world.rand.nextFloat() * 0.4F + 0.8F`.
fn pitch() -> f32 {
    use std::sync::atomic::{AtomicU64, Ordering};
    static SEED: AtomicU64 = AtomicU64::new(0x2545_F491_4F6C_DD1D);
    let mut x = SEED.load(Ordering::Relaxed);
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    SEED.store(x, Ordering::Relaxed);
    (x >> 40) as f32 / (1u64 << 24) as f32 * 0.4 + 0.8
}

fn is_air(host: &dyn Host, level: LevelRef, p: [i32; 3]) -> bool {
    level.block_state(host, p).is_some_and(|s| host.block_states().is_air(s).unwrap_or(false))
}

fn may_edit(host: &dyn Host, player: u128, p: [i32; 3], face: [i32; 3], stack: &ItemStack) -> bool {
    let Some(player) = host.player(player) else { return false };
    let face = match face {
        [0, -1, 0] => BlockFace::Down,
        [0, 0, -1] => BlockFace::North,
        [0, 0, 1] => BlockFace::South,
        [-1, 0, 0] => BlockFace::West,
        [1, 0, 0] => BlockFace::East,
        _ => BlockFace::Up,
    };
    player.may_use_item_at(host, p, face, stack).unwrap_or(false)
}

/// One use of the item in `hand` (`damageItem(1, player)`), none in creative.
fn wear(host: &mut dyn ServerHost, player: u128, hand: Hand) {
    let Some(p) = host.player(player) else { return };
    if p.is_creative(&*host).unwrap_or(false) {
        return;
    }
    let slot = match hand {
        Hand::Main => EquipmentSlot::MainHand,
        _ => EquipmentSlot::OffHand,
    };
    let _ = LivingRef::new(p.entity()).hurt_and_break(host, slot, 1);
}

pub(crate) fn use_on(tool: &str, side: HostSide, event: &mut UseOnEvent<'_>) -> Option<InteractionResult> {
    match tool {
        "ofanix" => place_on_face(side, event, "minecraft:cobblestone", "minecraft:entity.enderman.teleport", false),
        "terrain_eater" => place_on_face(side, event, "minecraft:torch", "minecraft:entity.player.burp", true),
        "totem_tool" => totem(side, event),
        _ => None,
    }
}

/// OfanixItem.onItemUse (cobblestone, the portal particle and the Enderman's sound) and TerrainEaterItem.onItemUse (a
/// torch where one can stand, the burp, one use): on the free cell in front of the clicked face.
fn place_on_face(side: HostSide, event: &mut UseOnEvent<'_>, block: &str, sound: &str, torch: bool) -> Option<InteractionResult> {
    let target = add(event.pos, event.face);
    let host: &dyn Host = match &side {
        HostSide::Server(h) => &**h,
        HostSide::Client(h) => &**h,
    };
    let level = here(host)?;
    if !may_edit(host, event.player, target, event.face, event.stack) || !is_air(host, level, target) {
        return None;
    }
    let state = if torch { torch_state(host, level, target, event.face)? } else { host.block_state_id(block)? };
    let HostSide::Server(host) = side else { return Some(InteractionResult::Success) };
    if !torch
        && let Some(at) = host.player(event.player).and_then(|p| p.entity().position(&*host))
        && let Some(portal) = PORTAL.get()
    {
        let _ = level.send_particles(host, &ParticleOptions::simple(*portal), None, at, [0.0; 3], 0.0, 1);
    }
    let _ = level.play_sound(host, sound, centre(target), SoundSource::Players, 1.0, pitch(), None);
    let _ = level.set_block(host, target, state, BlockUpdateFlags::NEIGHBORS | BlockUpdateFlags::CLIENTS);
    if torch {
        wear(host, event.player, event.hand);
    }
    Some(InteractionResult::Success)
}

/// `Blocks.torch.canPlaceBlockAt` + its `onBlockAdded`: a wall torch on the clicked side when it holds there, else a
/// torch on the floor, else on any wall that holds it.
fn torch_state(host: &dyn Host, level: LevelRef, at: [i32; 3], face: [i32; 3]) -> Option<BlockState> {
    let states = host.block_states();
    let floor = host.block_state_id("minecraft:torch")?;
    let wall = host.block_state_id("minecraft:wall_torch")?;
    let facing = |f: [i32; 3]| match f {
        [0, 0, -1] => Some("north"),
        [0, 0, 1] => Some("south"),
        [-1, 0, 0] => Some("west"),
        [1, 0, 0] => Some("east"),
        _ => None,
    };
    let mut tries = Vec::new();
    if let Some(f) = facing(face) {
        tries.push(wall.with(&states, "facing", f).ok()?);
    }
    tries.push(floor);
    for f in [[1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1]] {
        tries.push(wall.with(&states, "facing", facing(f)?).ok()?);
    }
    tries.into_iter().find(|s| level.can_survive(host, at, *s).unwrap_or(false))
}

/// TotemToolItem.onItemUse: not from below; the clicked block turns into its pair, with the hit sound and one use.
fn totem(side: HostSide, event: &mut UseOnEvent<'_>) -> Option<InteractionResult> {
    if event.face == [0, -1, 0] {
        return None;
    }
    let host: &dyn Host = match &side {
        HostSide::Server(h) => &**h,
        HostSide::Client(h) => &**h,
    };
    let level = here(host)?;
    let block = level.block(host, event.pos)?.id(host)?.to_owned();
    let to = totem_target(&block)?;
    let state = host.block_state_id(to)?;
    let HostSide::Server(host) = side else { return Some(InteractionResult::Success) };
    let _ = level.play_sound(host, "minecraft:entity.arrow.hit_player", centre(event.pos), SoundSource::Players, 1.0, pitch(), None);
    let _ = level.set_block(host, event.pos, state, BlockUpdateFlags::NEIGHBORS | BlockUpdateFlags::CLIENTS);
    wear(host, event.player, event.hand);
    Some(InteractionResult::Success)
}

/// SplatAxeItem.onLeftClickEntity: a slime (a magma cube is one too) is gone at once, with no drops.
pub(crate) fn splat(host: &mut dyn ServerHost, entity: i32, kind: &str) {
    if !matches!(kind, "minecraft:slime" | "minecraft:magma_cube") {
        return;
    }
    let Ok(id) = u32::try_from(entity) else { return };
    if let Some(e) = host.entity(id) {
        let _ = e.discard(host);
    }
}

// ---- The Booster (BoosterBlock.onEntityCollidedWithBlock)

/// The portal particle's key (`world.spawnParticle("portal", ...)`), from `register`.
pub(crate) static PORTAL: std::sync::OnceLock<ParticleKey> = std::sync::OnceLock::new();

static TOUCHES: Mutex<Vec<(String, u32)>> = Mutex::new(Vec::new());

pub(crate) fn booster_touch(dimension: &str, entity: i32) {
    let Ok(id) = u32::try_from(entity) else { return };
    let mut q = TOUCHES.lock().unwrap_or_else(|e| e.into_inner());
    if !q.iter().any(|(d, e)| d == dimension && *e == id) {
        q.push((dimension.to_owned(), id));
    }
}

/// The players that crossed a Booster in this level this tick: the booster sound, Speed IV for 32 ticks and their
/// horizontal motion times 1.5.
pub(crate) fn booster_tick(host: &mut dyn ServerHost) {
    let here_now: Vec<u32> = {
        let mut q = TOUCHES.lock().unwrap_or_else(|e| e.into_inner());
        if q.is_empty() {
            return;
        }
        let dim = host.dimension().to_string();
        let mut out = Vec::new();
        q.retain(|(d, e)| if *d == dim { out.push(*e); false } else { true });
        out
    };
    let speed = host.effect_key("minecraft:speed");
    for id in here_now {
        let Some(e) = host.entity(id) else { continue };
        let _ = e.play_sound(host, &format!("{NS}:booster"), 1.0, 1.0);
        if let Some(k) = speed {
            let _ = LivingRef::new(e).add_effect(host, &ActiveEffect::new(k, 32, 3, false, true, true));
        }
        if let Some(v) = e.delta_movement(&*host)
            && e.set_delta_movement(host, [v[0] * 1.5, v[1], v[2] * 1.5]).is_ok()
        {
            let _ = e.sync_velocity(host);
        }
    }
}

// ---- Tooltips

fn line(key: &str, italic: bool) -> (Text, u32) {
    let mut text = Text::translate(key, Vec::new());
    text.style.italic = italic.then_some(true);
    (text, 0xFF_AAAAAA)
}

pub(crate) fn tooltip(host: &dyn ClientHost, tool: &str) -> Vec<(Text, u32)> {
    match tool {
        "hunger_pill" => vec![line("tooltip.ztones.hunger_pill", false)],
        "terrain_eater" => vec![line("tooltip.ztones.terrain_eater", false)],
        // OfanixItem.addInformation: the two lines while Shift is held, else the hint.
        "ofanix" if host.modifiers().shift() => vec![line("tooltip.ztones.ofanix", false), line("tooltip.ztones.ofanix.sneak", false)],
        "ofanix" => vec![line("tooltip.ztones.ofanix.show", true)],
        _ => Vec::new(),
    }
}

#[allow(dead_code)]
pub(crate) fn is_ztones_item(host: &dyn Host, stack: &ItemStack) -> bool {
    id_of(host, stack).starts_with("ztones:")
}
