# Aliases

# config
alias vc="nvim ~/.config/nvim"
alias ghost="nvim ~/.config/ghostty"
alias setup='git --git-dir=$HOME/.setup --work-tree=$HOME'

# cli generic
alias cl="clear; clear; clear;"
alias md="mkdir"

# Eza

alias ls="eza --group-directories-first --sort=extension --color=always --no-filesize --icons=never --no-time --no-user --no-permissions"
alias ll="eza --long --group-directories-first --sort=extension --color=always --no-filesize --icons=never --no-time --no-user --no-permissions"
alias la="eza --all --group-directories-first --sort=extension --color=always --no-filesize --icons=never --no-time --no-user --no-permissions"
alias lla="eza --long --all --group-directories-first --sort=extension --color=always --no-filesize --icons=never --no-time --no-user --no-permissions"

alias ld="eza -D --sort=name --color=always --no-filesize --icons=never --no-time --no-user --no-permissions"
alias lld="eza -D --long --sort=name --color=always --no-filesize --icons=never --no-time --no-user --no-permissions"
alias llad="eza -D --long --all --sort=name --color=always --no-filesize --icons=never --no-time --no-user --no-permissions"

alias lf="eza -f --sort=extension --color=always --no-filesize --icons=never --no-time --no-user --no-permissions"
alias llf="eza -f --long --sort=extension --color=always --no-filesize --icons=never --no-time --no-user --no-permissions"
alias llaf="eza -f --long --all --sort=extension --color=always --no-filesize --icons=never --no-time --no-user --no-permissions"

alias lt1="eza --tree --level=1 --group-directories-first --sort=extension"
alias lt2="eza --tree --level=2 --group-directories-first --sort=extension"
alias lt3="eza --tree --level=3 --group-directories-first --sort=extension"

# python
alias python="python3"
alias pip="pip3"

# zoxide
alias cd="z"

# unreal engine build
alias uebuild='dotnet ~/personal/dev/opt/unreal_engine/UE_5.6/Engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.dll' 

# Function shorthands

# Git log
function gl() { 
    git --no-pager log --graph --pretty=format:"%h  %ad  %an %d %<(100,trunc)%s" --date=short --decorate "$@"
    echo ""
}
function glog() {
    git --no-pager log --graph --pretty=format:"%h  %ad  %an %d %<(100,trunc)%s" --date=short --decorate "$@"
    echo ""
}
