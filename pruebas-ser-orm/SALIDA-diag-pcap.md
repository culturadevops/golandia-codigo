# ¿Qué mensajes manda cada ORM por búsqueda por id?

> 2026-12-03 14:30, candado tomado. Regenerable con `python investigacion/diag_ser_orm_pcap.py`. tcpdump en la red de Postgres; se decodifican los mensajes del protocolo de Postgres.


## gorm

5920 paquetes con datos capturados; conexión del puerto 42852, paquetes 61 a 84:

```
→ PG   122 bytes  Bind + Execute + Sync
← PG    95 bytes  BindComplete + DataRow + CommandComplete + ReadyForQuery
→ PG   122 bytes  Bind + Execute + Sync
← PG    95 bytes  BindComplete + DataRow + CommandComplete + ReadyForQuery
→ PG   122 bytes  Bind + Execute + Sync
← PG    95 bytes  BindComplete + DataRow + CommandComplete + ReadyForQuery
→ PG   122 bytes  Bind + Execute + Sync
← PG    95 bytes  BindComplete + DataRow + CommandComplete + ReadyForQuery
→ PG   122 bytes  Bind + Execute + Sync
← PG    95 bytes  BindComplete + DataRow + CommandComplete + ReadyForQuery
→ PG   122 bytes  Bind + Execute + Sync
← PG    95 bytes  BindComplete + DataRow + CommandComplete + ReadyForQuery
→ PG   122 bytes  Bind + Execute + Sync
← PG    95 bytes  BindComplete + DataRow + CommandComplete + ReadyForQuery
→ PG   122 bytes  Bind + Execute + Sync
← PG    95 bytes  BindComplete + DataRow + CommandComplete + ReadyForQuery
→ PG   122 bytes  Bind + Execute + Sync
← PG    95 bytes  BindComplete + DataRow + CommandComplete + ReadyForQuery
→ PG   122 bytes  Bind + Execute + Sync
← PG    95 bytes  BindComplete + DataRow + CommandComplete + ReadyForQuery
→ PG   122 bytes  Bind + Execute + Sync
← PG    95 bytes  BindComplete + DataRow + CommandComplete + ReadyForQuery
→ PG   122 bytes  Bind + Execute + Sync
← PG    95 bytes  BindComplete + DataRow + CommandComplete + ReadyForQuery
```

## seaorm

5920 paquetes con datos capturados; conexión del puerto 55156, paquetes 61 a 84:

```
→ PG     5 bytes  Sync
← PG     6 bytes  ReadyForQuery
→ PG     5 bytes  Sync
← PG     6 bytes  ReadyForQuery
→ PG    71 bytes  Bind + Execute + C + Sync
← PG   100 bytes  BindComplete + DataRow + CommandComplete + 3 + ReadyForQuery
→ PG     5 bytes  Sync
← PG     6 bytes  ReadyForQuery
→ PG     5 bytes  Sync
← PG     6 bytes  ReadyForQuery
→ PG    71 bytes  Bind + Execute + C + Sync
← PG   100 bytes  BindComplete + DataRow + CommandComplete + 3 + ReadyForQuery
→ PG     5 bytes  Sync
← PG     6 bytes  ReadyForQuery
→ PG     5 bytes  Sync
← PG     6 bytes  ReadyForQuery
→ PG    71 bytes  Bind + Execute + C + Sync
← PG   100 bytes  BindComplete + DataRow + CommandComplete + 3 + ReadyForQuery
→ PG     5 bytes  Sync
← PG     6 bytes  ReadyForQuery
→ PG     5 bytes  Sync
← PG     6 bytes  ReadyForQuery
→ PG    71 bytes  Bind + Execute + C + Sync
← PG   100 bytes  BindComplete + DataRow + CommandComplete + 3 + ReadyForQuery
```

## seaorm-sin-ping

5920 paquetes con datos capturados; conexión del puerto 55318, paquetes 61 a 84:

```
→ PG    71 bytes  Bind + Execute + C + Sync
← PG   100 bytes  BindComplete + DataRow + CommandComplete + 3 + ReadyForQuery
→ PG     5 bytes  Sync
← PG     6 bytes  ReadyForQuery
→ PG    71 bytes  Bind + Execute + C + Sync
← PG   100 bytes  BindComplete + DataRow + CommandComplete + 3 + ReadyForQuery
→ PG     5 bytes  Sync
← PG     6 bytes  ReadyForQuery
→ PG    71 bytes  Bind + Execute + C + Sync
← PG   100 bytes  BindComplete + DataRow + CommandComplete + 3 + ReadyForQuery
→ PG     5 bytes  Sync
← PG     6 bytes  ReadyForQuery
→ PG    71 bytes  Bind + Execute + C + Sync
← PG   100 bytes  BindComplete + DataRow + CommandComplete + 3 + ReadyForQuery
→ PG     5 bytes  Sync
← PG     6 bytes  ReadyForQuery
→ PG    71 bytes  Bind + Execute + C + Sync
← PG   100 bytes  BindComplete + DataRow + CommandComplete + 3 + ReadyForQuery
→ PG     5 bytes  Sync
← PG     6 bytes  ReadyForQuery
→ PG    71 bytes  Bind + Execute + C + Sync
← PG   100 bytes  BindComplete + DataRow + CommandComplete + 3 + ReadyForQuery
→ PG     5 bytes  Sync
← PG     6 bytes  ReadyForQuery
```

> Terminó 2026-12-03 14:30.
