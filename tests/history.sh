set -eu
for suite in v3/companion v3/extended v4 v4.3 v4.5.1 v4.6 v4.7 v5.0/Production-2027; do
  cd "/archive/$suite"
  echo "$suite"
  case "$suite" in
    v4) python -m unittest test_demo ;;
    v4.*) python -m unittest test_engine ;;
    *) python -m unittest discover ;;
  esac
done
