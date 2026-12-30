#pragma once

#include <hyprland/src/layout/LayoutManager.hpp>
#include <hyprland/src/ipc/s2/S2.hpp>

namespace Snap {
    using DragEvent = Event::CEventBus::CCustomEvent;
    static SP<DragEvent> drag;
    static PHLWINDOWREF moving;
    static CHyprSignalListener motion, ended;

    static void stop() {
        motion.reset();
        ended.reset();
        moving.reset();
        if (drag) {
            HyprlandAPI::removeEvent(PHANDLE, drag->m_name);
            drag.reset();
        }
    }

    // A config reload creates a new Lua event handler. Register against that
    // handler, and release all listeners before the plugin can be unloaded.
    static int watch(lua_State* state) {
        stop();
        auto event = makeShared<DragEvent>("eitr.drag", std::vector<DragEvent::eType>{DragEvent::TYPE_WINDOW, DragEvent::TYPE_BOOL});
        if (!HyprlandAPI::addEvent(PHANDLE, event))
            return 0;
        drag = event;
        const auto& controller = g_layoutManager->dragController();
        motion = controller->m_events.motion.listen([] {
            const auto& current = g_layoutManager->dragController();
            if (current->mode() != MBIND_MOVE || current->draggingTiled() || !current->dragThresholdReached())
                return;
            const auto target = current->target();
            if (!target || !target->floating() || !target->window())
                return;
            moving = target->window();
            (void)drag->emit({moving, false});
        });
        ended = controller->m_events.ended.listen([] {
            // The controller has already cleared its target at this point.
            if (moving)
                (void)drag->emit({moving, true});
            moving.reset();
        });
        lua_pushboolean(state, true);
        return 1;
    }

    static int rebase(lua_State*) {
        // After restoring the size under the pointer, remember the new grab
        // offset so the following motion does not jump back to the old one.
        const auto& controller = g_layoutManager->dragController();
        const auto target = controller->target();
        if (target && moving && target->window() == moving.lock() && controller->mode() == MBIND_MOVE)
            controller->updateDragWindow();
        return 0;
    }

    static int overlay(lua_State* state) {
        const std::string data = luaL_checkstring(state, 1);
        if (!data.contains('\n'))
            IPC::Socket2::sock()->postEvent({"eitrsnap", data});
        return 0;
    }
}
