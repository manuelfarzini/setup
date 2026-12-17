# Zap installer
[ -f "${XDG_DATA_HOME:-$HOME/.local/share}/zap/zap.zsh" ] && source "${XDG_DATA_HOME:-$HOME/.local/share}/zap/zap.zsh"

# Core sources
plug "$HOME/.config/zsh/core.zsh"
plug "$HOME/.config/zsh/aliases.zsh"
plug "$HOME/.config/zsh/exports.zsh"
plug "$HOME/.config/zsh/functions.zsh"
plug "$HOME/.config/zsh/prompt.zsh"
plug "$HOME/.config/zsh/completions.zsh"

# Colors
autoload -Uz colors && colors

# Plugins
plug "zap-zsh/zsh-autosuggestions"
plug "zap-zsh/zsh-syntax-highlighting"
plug "zap-zsh/vim"
plug "zap-zsh/fzf"

# Static cursor
function zle-keymap-select {
    case $KEYMAP in
        vicmd)
            printf '\e[2 q'
            ;;
        viins|main)
            printf '\e[6 q'
            ;;
    esac
}
zle -N zle-keymap-select
function zle-line-init {
    printf '\e[6 q'
}
zle -N zle-line-init

# Syntax Highlighting
typeset -gA ZSH_HIGHLIGHT_STYLES
ZSH_HIGHLIGHT_STYLES[unknown-token]='fg=red'

# History Substring Search
typeset -g HISTORY_SUBSTRING_SEARCH_HIGHLIGHT_FOUND='fg=#81961f,bg=#f3f3f3,bold'

# Completions
zstyle ':completion:*' matcher-list '' 'm:{a-zA-Z}={A-Za-z}' 'r:|[._-]=* r:|=*' 'l:|=* r:|=*'

# Zoxide
eval "$(zoxide init zsh)"

# Fzf
source <(fzf --zsh)
autoload -U compinit; compinit
source ~/.config/zsh/plugins/fzf-tab/fzf-tab.plugin.zsh
source ~/.config/zsh/plugins/fzf-tab-source/fzf-tab-source.plugin.zsh
export FZF_DEFAULT_OPTS="
  --color=fg:#000000,bg:#f3f3f3,hl:#d19626
  --color=fg+:#000000,bg+:#e6e6e6,hl+:#81961f
  --color=info:#d19626,prompt:#81961f,pointer:#d19626
  --color=marker:#d19626,spinner:#d19626,header:#d19626"

# Bindings

bindkey -M viins -r '^[k'
bindkey -M viins -r '^[j'
bindkey -M vicmd -r '^[k'
bindkey -M vicmd -r '^[j'
bindkey -M viins '^[k' history-beginning-search-backward
bindkey -M viins '^[j' history-beginning-search-forward
bindkey -M vicmd '^[k' history-beginning-search-backward
bindkey -M vicmd '^[j' history-beginning-search-forward

# Pyenv
export PYENV_ROOT="$HOME/.pyenv"
command -v pyenv >/dev/null || export PATH="$PATH:$PYENV_ROOT/bin"
eval "$(pyenv init -)"

# Sdkman: must be at EOF
export SDKMAN_DIR="$HOME/.sdkman"
[[ -s "$HOME/.sdkman/bin/sdkman-init.sh" ]] && source "$HOME/.sdkman/bin/sdkman-init.sh"
