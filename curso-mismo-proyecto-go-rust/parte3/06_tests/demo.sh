source ../../comun.sh
construir
x 'cd go && go test -v -run TestProcesar ./... 2>&1 | grep -E "^(=== RUN|--- |ok|FAIL)"'
x 'cd rust && cargo test -q 2>&1 | grep -E "test result|running"'
x 'cd go && go vet ./... && echo "go vet: sin avisos"'
x 'cd rust && cargo clippy -q 2>&1 && echo "clippy: sin avisos"'
x 'wc -l go/api.go go/worker.go rust/src/api.rs rust/src/worker.rs'
x 'ls -l /usr/local/bin/corto-go /usr/local/bin/corto-rs | awk "{print \$5, \$9}"'
