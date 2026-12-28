# The body of a `suraes` for the packages page: `add` and `update` as the compiler words them, without a network.
case "$1" in
add)
    n="${2%%@*}"
    v="${2#*@}"
    [ "$v" = "$2" ] && v=0.4.0
    if [ "$n" = "nosuch" ]; then
        echo "\`nosuch\` is not an official package" >&2
        exit 1
    fi
    printf '%s = { git = "u", tag = "%s-v%s", dir = "%s" }\n' "$n" "$n" "$v" "$n" >> suraes.toml
    echo "added $n $v to suraes.toml"
    ;;
update) echo "2 package(s); suraes.lock updated" ;;
*) exec "$REAL" "$@" ;;
esac
