set -u
go install gofr.dev/cli/gofr@latest 2>&1 | tail -3
gofr version 2>&1; gofr help 2>&1 | head -30
mkdir -p /tmp/tienda && cd /tmp/tienda && gofr init -name=tienda 2>&1 | tail -5
find . -type f | sort; cat go.mod | head; cat main.go
gofr migrate create -name=create_productos 2>&1 | tail -3
find . -type f | sort
cat migrations/*.go
cp -r /tmp/tienda /t/explora/gofr-tienda
