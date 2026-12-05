source ../../comun.sh
construir
x 'find go rust -type f -not -path "*/target/*" | sort'
x 'cat go/go.mod'
x 'sed -n "/dependencies/,\$p" rust/Cargo.toml'
x 'cd go && go list -m all | wc -l'
x 'cd rust && cargo tree --prefix none -e normal | sort -u | wc -l'
x 'ls -l /usr/local/bin/corto-go /usr/local/bin/corto-rs | awk "{print \$5, \$9}"'
