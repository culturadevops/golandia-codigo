source ../../comun.sh
ver a_contador.go
go_correr a_contador.go
go_correr a_contador.go
echo '$ go run -race main.go'
(cd "$GO_DIR" && go run -race . 2>&1) > /tmp/race.txt; grep -E "WARNING: DATA RACE|Found|salió|exit status" /tmp/race.txt | sort | uniq -c
ver a_contador.rs; rs_correr a_contador.rs
ver b_atomico.go; go_correr b_atomico.go
ver b_atomico.rs; rs_correr b_atomico.rs
