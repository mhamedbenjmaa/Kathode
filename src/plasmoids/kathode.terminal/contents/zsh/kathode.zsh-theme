# SPDX-License-Identifier: GPL-3.0-or-later
# Two-line framed prompt, after the layout of Oh My Zsh's "jonathan" theme.
# Structure is drawn in greys, which the widget tints with the active palette;
# only states use a hue. Also works alone, without Oh My Zsh.

autoload -Uz add-zsh-hook vcs_info
zstyle ':vcs_info:*' enable git
zstyle ':vcs_info:git:*' check-for-changes true
zstyle ':vcs_info:git:*' stagedstr '+'
zstyle ':vcs_info:git:*' unstagedstr '*'
zstyle ':vcs_info:git:*' formats '%b' '%c%u'
zstyle ':vcs_info:git:*' actionformats '%b|%a' '%c%u'

_kathode_prompt() {
    typeset -g _kathode_code=$?
    vcs_info
    _kathode_draw
}

_kathode_draw() {
    local line='%F{244}' frame='%F{248}' text='%F{255}' off='%f%k%b'

    # Top row: path on the left, user@host on the right, rule in between.
    local who="%n@%m" where='%~'
    local -i room=$(( COLUMNS - ${#${(%)who}} - 9 ))
    (( room < 8 )) && { who='%n'; room=$(( COLUMNS - ${#${(%)who}} - 9 )); }
    (( room < 8 )) && room=8
    local -i used=${(m)#${(%)where}}
    (( used > room )) && used=$room
    local fill=${(l:$(( room - used + 1 ))::─:)}
    local top="${line}┌─${frame}(${text}%${room}<…<${where}%<<${frame})${line}${fill}"
    top+="${frame}(%F{252}${who}${frame})${line}─┐"

    # Bottom row: time, then git branch and state.
    local git=''
    if [[ -n $vcs_info_msg_0_ ]]; then
        git="${frame} · %F{114}${vcs_info_msg_0_//\%/%%}%F{221}${vcs_info_msg_1_}"
    fi
    PROMPT="${off}${top}"$'\n'"${line}└─${frame}(%F{252}%D{%H:%M:%S}${git}${frame})${line}─%(!.%F{203}#.%F{255}>)${off} "

    local failed=''
    (( _kathode_code )) && failed="%F{203}${_kathode_code} ↵ "
    RPROMPT="${off}${failed}${line}─${frame}(%F{252}%D{%a %d %b}${frame})${line}─┘${off}"
}
PS2='%F{244}──%F{248}(%F{252}%_%F{248})%F{244}─>%f '
ZLE_RPROMPT_INDENT=0
add-zsh-hook precmd _kathode_prompt
# Redraw the frame at its new width, unless the user already has a handler.
(( $+functions[TRAPWINCH] )) || TRAPWINCH() {
    _kathode_draw
    zle && zle reset-prompt
    return 0
}
# Run first, so that $? is still the status of the user's command.
precmd_functions=(_kathode_prompt ${precmd_functions:#_kathode_prompt})
