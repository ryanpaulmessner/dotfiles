// tmux-style copy mode for the terminal that had focus. The leader mod opens it on `[`.
// The terminal's selection is the cursor: this popup takes the keyboard and moves the
// selection's end with Herdr's own selection commands, so scrollback is followed for free.
// v starts or stops selecting, V selects whole lines, y or Enter copies and leaves, q leaves.

import { View, div } from 'gpui-kit';
import { h_flex } from 'gpui-base';
import { run, props, closeOverlay, focused, terminals, theme } from 'herdr';

// key -> direction for terminal.adjust_selection
const MOVE = {
  h: 'left',
  j: 'down',
  k: 'up',
  l: 'right',
  left: 'left',
  down: 'down',
  up: 'up',
  right: 'right',
  0: 'line_start',
  $: 'line_end',
  home: 'line_start',
  end: 'line_end',
  pageup: 'page_up',
  pagedown: 'page_down',
};
const CTRL_MOVE = { u: 'page_up', b: 'page_up', d: 'page_down', f: 'page_down' };

const same = (a, b) => a && b && a.row === b.row && a.col === b.col;

export default class Copy extends View {
  init(_props, cx) {
    this.handle = cx.focus_handle();
    this.handle.focus();
    this.terminal = focused()?.terminal ?? null;
    this.selecting = false;
    if (this.terminal) run('terminal.select', { terminal: this.terminal, at: 'cursor', mode: 'cell' });
  }

  selection() {
    const mine = terminals().find((t) => t.id === this.terminal || t.address === this.terminal);
    return mine?.selection ?? focused()?.selection ?? null;
  }

  // Close first: terminal.copy acts on the terminal that has keyboard focus.
  leave(copy) {
    closeOverlay(props().overlay);
    if (!this.terminal) return;
    if (copy) run('terminal.copy', {});
    run('terminal.clear_selection', { terminal: this.terminal });
  }

  // Returns false when the key is not a copy-mode key.
  act(e) {
    const m = e.modifiers ?? {};
    const raw = e.key ?? '';
    const key = raw.toLowerCase();
    const shifted = m.shift || (raw.length === 1 && raw !== key);
    const terminal = this.terminal;
    if (!terminal) return false;
    if (m.alt || m.platform) return false;

    const direction = m.control ? CTRL_MOVE[key] : shifted && key === 'g' ? 'end' : shifted ? MOVE[raw] : MOVE[key];
    if (direction) {
      run('terminal.adjust_selection', { terminal, direction });
      return true;
    }
    if (m.control) return false;
    if (key === 'g') {
      run('terminal.adjust_selection', { terminal, direction: 'home' });
      return true;
    }
    if (key === 'v') {
      const at = this.selection()?.end;
      if (shifted && at) {
        this.selecting = true;
        run('terminal.select', { terminal, at, to: at, mode: 'line' });
      } else {
        this.selecting = !this.selecting;
        if (at) run('terminal.select', { terminal, at, to: at, mode: 'cell' });
      }
      return true;
    }
    if (key === 'y' || key === 'enter') {
      this.leave(true);
      return true;
    }
    return false;
  }

  render(cx) {
    const t = theme();
    // While not selecting, a move must carry the whole cursor, not stretch a selection:
    // collapse it onto its moving end.
    const s = this.selection();
    if (this.terminal && !this.selecting && s && !same(s.start, s.end)) {
      run('terminal.select', { terminal: this.terminal, at: s.end, to: s.end, mode: 'cell' });
    }
    const hint = !this.terminal
      ? 'no terminal has focus · any key closes'
      : this.selecting
        ? 'selecting: h j k l · 0 $ · g G · ctrl-u ctrl-d · y copies and leaves · v stops · q leaves'
        : 'h j k l move · 0 $ line · g G top bottom · ctrl-u ctrl-d page · v select · V lines · q leaves';
    return h_flex()
      .id('copy')
      .track_focus(this.handle)
      .on_key_down((e, cx) => {
        const k = e.key ?? '';
        if (['shift', 'control', 'alt', 'platform', 'meta', 'super'].includes(k)) return;
        if (!this.act(e)) this.leave(false);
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
      .child(
        div()
          .px(8)
          .py(2)
          .rounded(5)
          .bg(t.accent)
          .text_color(t.background)
          .font_semibold()
          .child(this.selecting ? 'SELECT' : 'COPY'),
      )
      .child(div().flex_1().truncate().text_color(t.muted).child(hint));
  }
}
