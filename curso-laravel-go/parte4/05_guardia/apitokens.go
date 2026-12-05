// Package apitokens es la guardia de la API: lee «Authorization: Bearer <token>» y busca al
// usuario por el SHA-256 del token. Sin token, o con uno que no existe, devuelve nil.
package apitokens

import (
	"crypto/sha256"
	"encoding/hex"

	"go.laravel.com/auth"
	"go.laravel.com/model"
	"go.laravel.com/web"

	"app/models"
)

func User(r *web.Request) (*models.User, error) {
	token := r.BearerToken()
	if token == "" {
		return nil, nil
	}
	sum := sha256.Sum256([]byte(token))
	user, err := model.Query[models.User]().WhereEq("api_token", hex.EncodeToString(sum[:])).First(r)
	return auth.Found(&user, err)
}
