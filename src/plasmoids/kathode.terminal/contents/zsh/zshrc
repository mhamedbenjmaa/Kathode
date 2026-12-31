# SPDX-License-Identifier: GPL-3.0-or-later
# Used by the Kathode terminal widget only; your own files are never modified.
# Order: your .zshrc if you have one, else Oh My Zsh if installed, then our prompt.
_kathode_dir=$ZDOTDIR
if [[ -n $KATHODE_ZDOTDIR ]]; then
    export ZDOTDIR=$KATHODE_ZDOTDIR
else
    unset ZDOTDIR
fi
unset KATHODE_ZDOTDIR

# Some distributions ship Powerlevel10k: no setup wizard or early prompt here.
POWERLEVEL9K_DISABLE_CONFIGURATION_WIZARD=true
__p9k_instant_prompt_disabled=1

if [[ -r ${ZDOTDIR:-$HOME}/.zshrc ]]; then
    source ${ZDOTDIR:-$HOME}/.zshrc
elif [[ -r ${ZSH:-$HOME/.oh-my-zsh}/oh-my-zsh.sh ]]; then
    export ZSH=${ZSH:-$HOME/.oh-my-zsh}
    ZSH_THEME=""
    plugins=(git)
    zstyle ':omz:update' mode disabled
    source $ZSH/oh-my-zsh.sh
else
    HISTFILE=${HISTFILE:-$HOME/.zsh_history} HISTSIZE=10000 SAVEHIST=10000
    setopt share_history hist_ignore_dups
    autoload -Uz compinit && compinit
    bindkey -e
fi

(( $+functions[powerlevel10k_plugin_unload] )) && powerlevel10k_plugin_unload
source $_kathode_dir/kathode.zsh-theme
# The terminal's own blue is hard to read on black.
export LS_COLORS="${LS_COLORS:+$LS_COLORS:}di=38;5;117"
zstyle ':completion:*' list-colors ${(s.:.)LS_COLORS}
unset _kathode_dir
