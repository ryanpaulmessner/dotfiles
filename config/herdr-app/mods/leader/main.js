// A tmux-style leader key. keys.json binds ctrl-s to "mod.open:leader"; this popup takes the
// keyboard, runs the command for the next key, and closes. Resize and swap keep it open so the
// key can be repeated, as tmux's repeatable bindings do. Esc or any unmapped key cancels.

import { View, div } from 'gpui-kit';
import { h_flex } from 'gpui-base';
import { run, props, closeOverlay, openOverlay, theme } from 'herdr';

const DIRECTION = { h: 'left', j: 'down', k: 'up', l: 'right' };

// key -> [command, args]. Plain keys only; shifted and ctrl keys are handled in `act`.
const ONCE = {
  s: ['pane.split', { direction: 'down' }],
  v: ['pane.split', { direction: 'right' }],
  z: ['pane.zoom', {}],
  c: ['tab.new', {}],
  n: ['tab.next', {}],
  p: ['tab.prev', {}],
  ',': ['tab.rename', {}],
  w: ['mod.open', { name: 'picker' }],
  '[': ['mod.open', { name: 'copy' }],
  ']': ['terminal.paste', {}],
};

export default class Leader extends View {
  init(_props, cx) {
    this.handle = cx.focus_handle();
    this.handle.focus();
    this.sticky = null;
  }

  close() {
    closeOverlay(props().overlay);
  }

  once(name, args) {
    this.close();
    run(name, args);
  }

  // Returns false when the key is not a leader key.
  act(e) {
    const m = e.modifiers ?? {};
    const raw = e.key ?? '';
    const key = raw.toLowerCase();
    const shifted = m.shift || (raw.length === 1 && raw !== key);
    const direction = DIRECTION[key];

    if (direction && m.control) {
      this.sticky = 'resize';
      run('pane.resize', { direction, px: 40 });
      return true;
    }
    if (direction && shifted) {
      this.sticky = 'swap';
      run('pane.swap', { direction });
      return true;
    }
    if (m.control && key === 's') {
      this.once('terminal.send_key', { keys: 'ctrl-s' });
      return true;
    }
    if (m.control || m.alt || m.platform) return false;
    if (direction) {
      this.once('pane.go', { direction });
      return true;
    }
    if (shifted && key === 's') {
      this.once('mod.open', { name: 'picker' });
      return true;
    }
    if (key === 'x') {
      this.close();
      openOverlay({
        mod: 'confirm',
        kind: 'dialog',
        props: { title: 'Close this pane?', detail: 'Its terminal ends.', command: { name: 'pane.close', args: {} } },
      });
      return true;
    }
    if (/^[1-9]$/.test(key)) {
      this.once('tab.select', { index: Number(key) });
      return true;
    }
    const entry = shifted ? undefined : ONCE[key];
    if (entry) {
      this.once(entry[0], entry[1]);
      return true;
    }
    return false;
  }

  render(cx) {
    const t = theme();
    const hint =
      this.sticky === 'resize'
        ? 'resize: ctrl-h j k l again · any other key ends'
        : this.sticky === 'swap'
          ? 'swap: H J K L again · any other key ends'
          : 'h j k l move · s v split · z zoom · x close · c new tab · n p 1-9 tabs · , rename · w S go to · [ copy · ] paste';
    return h_flex()
      .id('leader')
      .track_focus(this.handle)
      .on_key_down((e, cx) => {
        const k = e.key ?? '';
        if (['shift', 'control', 'alt', 'platform', 'meta', 'super'].includes(k)) return;
        if (!this.act(e)) this.close();
        cx.stop_propagation();
        cx.notify();
      })
      .size_full()
      .px(14)
      .gap(12)
      .items_center()
      .rounded(8)
      .bg(t.popover)
      .text_size(12)
      .child(div().px(8).py(2).rounded(5).bg(t.accent).text_color(t.background).font_semibold().child('LEADER'))
      .child(div().flex_1().truncate().text_color(t.muted).child(hint));
  }
}
