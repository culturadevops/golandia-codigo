-- El mismo esquema para los dos ORM (lo crea el orquestador; ningún AutoMigrate).
DROP TABLE IF EXISTS posts;
DROP TABLE IF EXISTS usuarios;
CREATE TABLE usuarios (
  id     BIGSERIAL PRIMARY KEY,
  nombre TEXT NOT NULL,
  email  TEXT NOT NULL UNIQUE,
  edad   INTEGER NOT NULL
);
CREATE TABLE posts (
  id         BIGSERIAL PRIMARY KEY,
  usuario_id BIGINT NOT NULL REFERENCES usuarios(id),
  titulo     TEXT NOT NULL,
  cuerpo     TEXT NOT NULL
);
CREATE INDEX posts_usuario_id ON posts(usuario_id);
