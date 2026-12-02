# Playbook — segurança

## T01 Consultas parametrizadas (AP-01)

```python
# antes
cursor.execute("SELECT * FROM users WHERE email = '" + email + "'")
# depois
cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
```

Filtros dinâmicos: monte só os fragmentos fixos e acumule os parâmetros.

```python
sql, params = ["SELECT * FROM items WHERE 1=1"], []
if term:
    sql.append("AND name LIKE ?"); params.append(f"%{term}%")
cursor.execute(" ".join(sql), params)
```

```js
// antes
db.all(`SELECT * FROM users WHERE email = '${email}'`, cb);
// depois
db.all('SELECT * FROM users WHERE email = ?', [email], cb);
```

Nomes de coluna e ordenação vindos do cliente: validar contra lista permitida.

## T02 Segredos para o ambiente (AP-02)

```python
# antes
app.config["SECRET_KEY"] = "abc123"
# depois (config/settings.py)
import os, secrets
class Settings:
    def __init__(self, env=os.environ):
        self.production = env.get("APP_ENV") == "production"
        self.secret_key = env.get("SECRET_KEY") or self._dev_secret()
        self.debug = env.get("APP_DEBUG", "false").lower() == "true"
    def _dev_secret(self):
        if self.production:
            raise RuntimeError("SECRET_KEY é obrigatória em produção")
        return secrets.token_hex(32)
```

```js
// config/index.js
const required = (name) => {
  if (!process.env[name] && process.env.NODE_ENV === 'production') throw new Error(`${name} obrigatória`);
  return process.env[name] || '';
};
module.exports = { port: Number(process.env.PORT) || 3000, paymentKey: required('PAYMENT_GATEWAY_KEY') };
```

Segredo que já esteve no repositório deve ser **rotacionado**: registre como pendência para o usuário.

## T03 Proteger endpoint administrativo (AP-04)

```python
def admin_required(settings):
    def decorator(view):
        @functools.wraps(view)
        def wrapper(*args, **kwargs):
            sent = request.headers.get("X-Admin-Token", "")
            if not settings.admin_token or not hmac.compare_digest(sent.encode(), settings.admin_token.encode()):
                raise ForbiddenError("Acesso negado")
            return view(*args, **kwargs)
        return wrapper
    return decorator
```

```js
const requireAdmin = (config) => (req, res, next) => {
  const sent = Buffer.from(req.get('X-Admin-Token') || '');
  const expected = Buffer.from(config.adminToken || '');
  const ok = expected.length > 0 && sent.length === expected.length && crypto.timingSafeEqual(sent, expected);
  return ok ? next() : next(new ForbiddenError('Acesso negado'));
};
```

Endpoint que executa SQL enviado pelo cliente: além do token, aceite apenas uma instrução de leitura,
em conexão somente leitura.

## T04 Hash de senha e serialização segura (AP-05)

```python
# antes
self.password = hashlib.md5(pwd.encode()).hexdigest()
# depois (Werkzeug já vem com Flask)
from werkzeug.security import generate_password_hash, check_password_hash
self.password = generate_password_hash(pwd)
check_password_hash(self.password, pwd)
```

```js
// sem dependência nova: scrypt do próprio Node
const hash = (pwd) => { const salt = crypto.randomBytes(16).toString('hex');
  return `${salt}:${crypto.scryptSync(pwd, salt, 64).toString('hex')}`; };
const verify = (pwd, stored) => { const [salt, key] = stored.split(':');
  return crypto.timingSafeEqual(Buffer.from(key, 'hex'), crypto.scryptSync(pwd, salt, 64)); };
```

- Seeds também gravam hash. Bancos existentes com senha antiga: migrar no próximo login válido ou documentar a recriação.
- Serialização por **lista de campos permitidos**; senha e hash nunca saem.
- Login compara hash no código, não na cláusula `WHERE`.
- Sem senha padrão: se a API a tornava opcional, gere uma aleatória e registre.
- Log de pagamento: no máximo os 4 últimos dígitos; nunca a chave.

## T05 Token assinado e privilégio (AP-09)

```python
# antes
"token": "fake-token-" + str(user.id)
# depois (itsdangerous já vem com Flask)
from itsdangerous import URLSafeTimedSerializer
token = URLSafeTimedSerializer(settings.secret_key, salt="auth").dumps({"uid": user.id})
```

- Mantenha o mesmo campo na resposta.
- Papel privilegiado informado pelo cliente exige o token de administrador (T03).
- Ofereça o middleware de verificação; impor em rotas comuns é mudança de contrato (ver guidelines).
