//! Variant cycling: with the cycle key held (Left Ctrl by default, `ClientProxy.cycleKey`), the mouse wheel turns the
//! held decorative stone into the next or previous of its 16 variants (`ZtoneCycleMessage` / `ZtoneCycleHandler`).
//! The client only asks; the server checks the slot and the item and swaps the stack.

use crate::{NS, VARIANTS, id_of, ztone_of};
use mod_api::*;

pub(crate) const KEY: &str = "cycle";
pub(crate) const CHANNEL: &str = "ztones:cycle";

/// `ZtoneCycleMessage`: the hotbar slot the client saw and the way.
#[derive(Wire)]
pub(crate) struct Cycle {
    pub slot: i32,
    pub forward: bool,
}

static TOKEN: std::sync::OnceLock<ToServer<Cycle>> = std::sync::OnceLock::new();

pub(crate) fn register(r: &mut dyn Registrar) {
    r.register_key_mapping(
        KeyRegistration::new(KEY, "key.keyboard.left.control")
            .label("key.ztones.cycle")
            .category("key.categories.ztones")
            .context(KeyConflictContext::InGame),
    );
    let token = r.payload_handlers().registrar("1").play_to_server_typed::<Cycle>(PayloadId(CHANNEL.into()), |value, cx| {
        let uuid = cx.player().map_err(|e| format!("{e:?}"))?.uuid();
        let host = cx.server_host().map_err(|e| format!("{e:?}"))?;
        on_server(host, uuid, &value);
        Ok(())
    });
    let _ = TOKEN.set(token);
}

/// The key's name for the tooltip (`Keyboard.getKeyName(cycleKey.getKeyCode())`).
pub(crate) fn key_name(host: &dyn ClientHost) -> Text {
    host.mod_key_mapping(NS, KEY)
        .ok()
        .and_then(|m| m.translated_key_message(host).ok())
        .unwrap_or_else(|| Text::literal("LCONTROL"))
}

/// `ClientProxy.processMouseEvent`: the wheel with the key held, no screen open and a stone in hand is a cycle,
/// and the hotbar doesn't scroll.
pub(crate) fn scrolled(host: &mut dyn ClientHost, delta: f64) -> bool {
    if delta == 0.0 {
        return false;
    }
    let held = host.mod_key_mapping(NS, KEY).is_ok_and(|m| m.is_down(&*host).unwrap_or(false));
    if !held {
        return false;
    }
    let Some(player) = host.local_player() else { return false };
    let Some(slot) = player.selected_slot(&*host) else { return false };
    let stone = player
        .with_inventory(&*host, |view| view.get(slot as u32).is_some_and(|s| s.item().id(&*host).and_then(ztone_of).is_some()))
        .unwrap_or(false);
    if !stone {
        return false;
    }
    if let Some(token) = TOKEN.get() {
        let _ = token.send(host, &Cycle { slot: slot as i32, forward: delta > 0.0 });
    }
    true
}

/// The next (`forward`) or previous variant's id.
pub(crate) fn next(id: &str, forward: bool) -> Option<String> {
    let (kind, n) = ztone_of(id)?;
    let m = (n + VARIANTS + if forward { 1 } else { VARIANTS - 1 }) % VARIANTS;
    Some(format!("{NS}:{kind}_{m}"))
}

/// `ZtoneCycleHandler.onMessage`: still that slot, still a stone; the stack becomes the next variant, count kept.
fn on_server(host: &mut dyn ServerHost, uuid: u128, message: &Cycle) {
    let Some(player) = host.player(uuid) else { return };
    if player.selected_slot(&*host).map(|s| s as i32) != Some(message.slot) {
        return;
    }
    let living = LivingRef::new(player.entity());
    let Some(stack) = crate::held(host, uuid, Hand::Main) else { return };
    let Some(to) = next(&id_of(&*host, &stack), message.forward) else { return };
    let Some(key) = host.item_key(&Identifier::parse(&to).ok().unwrap_or_else(|| Identifier::parse("minecraft:air").unwrap())) else { return };
    let Some(out) = ItemStack::new(key, stack.count()) else { return };
    let _ = living.set_hand_item(host, Hand::Main, Some(out));
}

#[cfg(test)]
mod tests {
    use super::next;

    #[test]
    fn cycles_wrap() {
        assert_eq!(next("ztones:agon_15", true).as_deref(), Some("ztones:agon_0"));
        assert_eq!(next("ztones:agon_0", false).as_deref(), Some("ztones:agon_15"));
        assert_eq!(next("ztones:tile_3", true).as_deref(), Some("ztones:tile_4"));
        assert_eq!(next("ztones:aurora", true), None);
        assert_eq!(next("ztones:agon_16", true), None);
    }
}
