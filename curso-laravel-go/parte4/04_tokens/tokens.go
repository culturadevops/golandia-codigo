// Package tokens entrega un token de API a quien manda un correo y una contraseña válidos.
package tokens

import (
	"crypto/rand"
	"crypto/sha256"
	"encoding/hex"
	"net/http"

	"go.laravel.com/db"
	"go.laravel.com/hash"
	"go.laravel.com/model"
	"go.laravel.com/validation"
	"go.laravel.com/validation/rule"
	"go.laravel.com/web"

	"app/models"
)

type Credenciales struct {
	Email    string `json:"email" transform:"lowercase"`
	Password string `json:"password"`
}

func (f *Credenciales) Rules() validation.Rules {
	return validation.For(f,
		rule.Field(&f.Email, rule.Required, rule.Email),
		rule.Field(&f.Password, rule.Required),
	)
}

func Store(r *web.Request) *web.Response {
	form, err := r.Validate[Credenciales]()
	if err != nil {
		return web.Fail(err)
	}
	user, err := model.Query[models.User]().WhereEq("email", form.Email).First(r)
	if err != nil && !db.IsNotFound(err) {
		return web.Fail(err)
	}
	if err != nil || !hash.Check(form.Password, user.Password) {
		return web.JSON(map[string]string{"error": "credenciales inválidas"}).WithStatus(http.StatusUnauthorized)
	}
	token := rand.Text() // 26 caracteres al azar; se entrega una vez y se guarda solo su SHA-256
	sum := sha256.Sum256([]byte(token))
	if err := model.Update(r, &user, db.Values{"api_token": hex.EncodeToString(sum[:])}); err != nil {
		return web.Fail(err)
	}
	return web.Created(map[string]string{"token": token})
}
