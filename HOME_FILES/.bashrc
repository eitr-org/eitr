#
# ~/.bashrc
#

# If not running interactively, don't do anything
[[ $- != *i* ]] && return

alias ls='ls --color=auto'
alias grep='grep --color=auto'
PS1='[\u@\h \W]\$ '

_eitr_ai_hook="${EITR_LIBRARY_ROOT:-/usr/share/eitr/lib}/ai-accounts.sh"
if [[ -r "$_eitr_ai_hook" ]]; then
  source "$_eitr_ai_hook"
fi
unset _eitr_ai_hook

#THIS MUST BE AT THE END OF THE FILE FOR SDKMAN TO WORK!!!
export SDKMAN_DIR="$HOME/.sdkman"
[[ -s "$HOME/.sdkman/bin/sdkman-init.sh" ]] && source "$HOME/.sdkman/bin/sdkman-init.sh"
