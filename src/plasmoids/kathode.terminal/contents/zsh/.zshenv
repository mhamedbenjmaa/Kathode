# SPDX-License-Identifier: GPL-3.0-or-later
# Read instead of ~/.zshenv, because the widget points ZDOTDIR here.
[[ -r ${KATHODE_ZDOTDIR:-$HOME}/.zshenv ]] && source ${KATHODE_ZDOTDIR:-$HOME}/.zshenv
