# Omarchy: make the Powerlevel10k prompt follow the system theme.
#
# Ghostty loads the live Omarchy theme as its 16-colour palette, but p10k.zsh
# asks for fixed xterm-256 codes, which no theme changes. On Omarchy, map every
# fixed code onto the nearest of the 16 palette colours; the terminal then
# recolours the prompt on a theme switch, open shells included.
# Called from zshrc right after p10k.zsh is sourced. Other hosts: no-op.

# xterm-256 code (16-255) -> palette index (0-15), by hue; greys by brightness.
_omarchy_ansi_for() {
  local -i c=$1 r g b max min d
  local -F h
  if (( c >= 232 )); then
    r=$(( 8 + (c - 232) * 10 )) g=$r b=$r
  else
    (( c -= 16 ))
    r=$(( c / 36 )) g=$(( c / 6 % 6 )) b=$(( c % 6 ))
    (( r = r ? 55 + 40 * r : 0, g = g ? 55 + 40 * g : 0, b = b ? 55 + 40 * b : 0 ))
  fi
  max=$(( r > g ? (r > b ? r : b) : (g > b ? g : b) ))
  min=$(( r < g ? (r < b ? r : b) : (g < b ? g : b) ))
  d=$(( max - min ))
  if (( d < 40 )); then
    # 0 background, 8 muted, 7 foreground, 15 bright foreground
    if (( max < 50 )); then REPLY=0
    elif (( max < 140 )); then REPLY=8
    elif (( max < 220 )); then REPLY=7
    else REPLY=15
    fi
    return
  fi
  if (( max == r )); then h=$(( 60.0 * (g - b) / d ))
  elif (( max == g )); then h=$(( 60.0 * (b - r) / d + 120 ))
  else h=$(( 60.0 * (r - g) / d + 240 ))
  fi
  (( h < 0 )) && (( h += 360 ))
  if (( h < 20 || h >= 335 )); then REPLY=1  # red
  elif (( h < 70 )); then REPLY=3            # yellow, orange
  elif (( h < 160 )); then REPLY=2           # green
  elif (( h < 200 )); then REPLY=6           # cyan
  elif (( h < 250 )); then REPLY=4           # blue
  else REPLY=5                               # magenta
  fi
}

# Rewrite %<n>F / %<n>K prompt escapes inside a string.
_omarchy_remap_escapes() {
  local s=$1 out=
  while [[ $s =~ '%([0-9]+)([FK])' ]]; do
    out+=${s[1,MBEGIN-1]}
    if (( match[1] >= 16 )); then
      _omarchy_ansi_for $match[1]
      out+="%${REPLY}${match[2]}"
    else
      out+=$MATCH
    fi
    s=${s[MEND+1,-1]}
  done
  REPLY=$out$s
}

omarchy_p10k_follow_theme() {
  [[ -d ~/.local/state/omarchy/current/theme ]] || return 0
  emulate -L zsh
  setopt extended_glob
  local name value
  for name in ${(k)parameters[(I)POWERLEVEL9K_*]}; do
    [[ ${parameters[$name]} == scalar* ]] || continue
    value=${(P)name}
    if [[ $name == *(FOREGROUND|BACKGROUND|COLOR) && $value == <16-255> ]]; then
      _omarchy_ansi_for $value
      typeset -g $name=$REPLY
    elif [[ $value == *%<->[FK]* ]]; then
      _omarchy_remap_escapes $value
      typeset -g $name=$REPLY
    fi
  done
  # The git formatter hard-codes its colours as escapes in the function body.
  if (( $+functions[my_git_formatter] )); then
    _omarchy_remap_escapes $functions[my_git_formatter]
    functions[my_git_formatter]=$REPLY
  fi
}
