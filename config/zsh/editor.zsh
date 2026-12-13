export EDITOR="nvim"
export VISUAL="nvim"
# this is a fix because elixir editors need to be opened in a separate window
# see https://github.com/elixir-ecto/ecto/issues/1581#issuecomment-233126107
if [[ -n $TMUX ]]; then
  export ELIXIR_EDITOR='tmux display-popup -E -w 80% -h 80% "nvim +__LINE__ __FILE__"'
elif [[ -n $HC_TERMINAL_ID ]]; then
  export ELIXIR_EDITOR='herdr-app do terminal.open --place right --folder "$PWD" --argv '\''["nvim", "+__LINE__", "__FILE__"]'\'''
else
  export ELIXIR_EDITOR='nvim +__LINE__ "__FILE__"'
fi
export PLUG_EDITOR="$ELIXIR_EDITOR"
export ECTO_EDITOR="$ELIXIR_EDITOR"
