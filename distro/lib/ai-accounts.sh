# shellcheck shell=bash
# Sourced by zsh and bash. The snapshot contains data, never shell commands.
_eitr_ai_apply() {
    local variable=$1 target=$2 owner="EITR_AI_$1" current managed
    if [[ -n ${ZSH_VERSION-} ]]; then
        # Indirect parameter expansion in zsh.
        # shellcheck disable=SC2296
        current=${(P)variable-}
        # shellcheck disable=SC2296
        managed=${(P)owner-}
        if (( ${+parameters[$variable]} )) && [[ -z $managed || $current != "$managed" ]]; then
            unset "$owner"
            return
        fi
    else
        current=${!variable-}
        managed=${!owner-}
        if [[ -v $variable && ( -z $managed || $current != "$managed" ) ]]; then
            unset "$owner"
            return
        fi
    fi
    if [[ $target == - ]]; then
        unset "$variable" "$owner"
    else
        export "$variable=$target" "$owner=$target"
    fi
}

_eitr_ai_refresh() {
    local snapshot="${XDG_STATE_HOME:-$HOME/.local/state}/eitr/ai-accounts.rules"
    local generation='' line variable prefix target directory
    local -A chosen
    # Only read the generation on an unchanged prompt. Atomic replaces can
    # happen more than once within the resolution of a shell timestamp.
    if [[ -f $snapshot && -r $snapshot ]]; then
        {
            IFS= read -r generation || return 0
            if [[ $generation != "${_eitr_ai_generation-}" ]]; then
                _eitr_ai_rules=()
                while IFS= read -r line; do
                    _eitr_ai_rules+=("$line")
                done
            fi
        } < "$snapshot"
    else
        _eitr_ai_rules=()
    fi
    if [[ $generation == "${_eitr_ai_generation-}" && $PWD == "${_eitr_ai_pwd-}" ]]; then
        return 0
    fi
    _eitr_ai_generation=$generation
    _eitr_ai_pwd=$PWD
    if [[ -n ${ZSH_VERSION-} ]]; then
        directory=${PWD:A}
    else
        directory=$(builtin pwd -P) || return 0
    fi
    for line in "${_eitr_ai_rules[@]}"; do
        variable=${line%%$'\t'*}
        target=${line##*$'\t'}
        prefix=${line#*$'\t'}
        prefix=${prefix%$'\t'*}
        case $variable in
            CLAUDE_CONFIG_DIR|CODEX_HOME|GEMINI_CLI_HOME|GROK_HOME|COPILOT_HOME|PI_CODING_AGENT_DIR) ;;
            *) continue ;;
        esac
        if [[ $prefix == / || $directory == "$prefix" || $directory == "$prefix/"* ]]; then
            chosen[$variable]=$target
        fi
    done
    for variable in CLAUDE_CONFIG_DIR CODEX_HOME GEMINI_CLI_HOME GROK_HOME COPILOT_HOME PI_CODING_AGENT_DIR; do
        _eitr_ai_apply "$variable" "${chosen[$variable]:--}"
    done
}

if [[ -n ${ZSH_VERSION-} ]]; then
    autoload -Uz add-zsh-hook
    add-zsh-hook chpwd _eitr_ai_refresh
    add-zsh-hook precmd _eitr_ai_refresh
elif [[ " ${PROMPT_COMMAND[*]-} " != *" _eitr_ai_refresh "* ]]; then
    PROMPT_COMMAND+=(_eitr_ai_refresh)
fi
_eitr_ai_refresh
