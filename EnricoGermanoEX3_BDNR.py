from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi

uri = "mongodb+srv://enrico:1231@branquinho.nrltls5.mongodb.net/?appName=Branquinho"

client = MongoClient(uri, server_api=ServerApi('1'))
global db
db = client.MercadoLivre

import redis
import hashlib, uuid


key = 0
sub = 0

r = redis.Redis(
    host='redis-10219.c323.us-east-1-2.ec2.cloud.redislabs.com',
    port=10219,
    decode_responses=True,
    username="default",
    password="oe77u3ets6vrUQzQnZItW8GcniBMKkii",
)

def hash_senha(senha):
    return hashlib.sha256(senha.encode()).hexdigest()


def cadastrar(username, senha, email):
    mycol = db.Usuarios
    if mycol.find_one({"email": email}):
        return "Erro: email já cadastrado"
    mycol.insert_one({
        "username": username,
        "senha":    hash_senha(senha),
        "email":    email
    })
    return "Cadastro realizado!"

def login(email, senha):
    mycol = db.Usuarios
    usuario = mycol.find_one({"email": email})
    if not usuario:
        return None, "Email não encontrado"
    if usuario["senha"] != hash_senha(senha):
        return None, "Senha incorreta"
    token = str(uuid.uuid4())
    r.setex(f"sessao:{token}", SESSION_TTL, email)
    return token, "Login realizado!"

def listar_fav():
    print("\n--- Usuários cadastrados ---")
    mycol = db.Usuarios
    usuarios = list(mycol.find({}, {"_id": 0, "nome": 1, "email": 1}))
    for i, u in enumerate(usuarios):
        print(f"{i+1} - {u.get('nome')} ({u.get('email')})")

    escolha = input("Número do usuário: ").strip()
    try:
        usuario = usuarios[int(escolha) - 1]
    except:
        print("Opção inválida.")
        return

    email = usuario.get("email")
    chave = f"fav:{email}"

    fav_redis = r.hgetall(chave)
    if fav_redis:
        print(f"\nFavorito em cache de {email}:")
        for k, v in fav_redis.items():
            print(f"  {k}: {v}")
    else:
        print(f"\nNenhum cache encontrado para fav:{email}")

    doc = mycol.find_one({"email": email})
    if not doc:
        doc = mycol.find_one({"nome": usuario.get("nome")})

    if not doc:
        print("Usuário não encontrado.")
        return

    fav_mongo = doc.get("favorito")
    if not fav_mongo:
        print("Nenhum favorito cadastrado.")
        return

    print(f"\nFavorito salvo no banco de {email}:")
    print(f"  Nome:      {fav_mongo.get('nome', '-')}")
    print(f"  Descrição: {fav_mongo.get('descricao', '-')}")
    print(f"  Valor:     {fav_mongo.get('valor', '-')}")

    if not fav_redis:
        fav_para_redis = {
            "nome":      str(fav_mongo.get("nome", "")),
            "descricao": str(fav_mongo.get("descricao", "")),
            "valor":     str(fav_mongo.get("valor", "")),
        }
        r.hset(chave, mapping=fav_para_redis)
        r.expire(chave, 600)
        print(f"\nFavorito cacheado em fav:{email} (TTL: 10min)")

def menu_vendedor():
    while True:
        print("\n--- Vendedor ---")
        print("1-Create  2-Read  3-Update  4-Delete  V-Voltar")
        sub = input("Opção: ").strip()
        if sub == 'V': break
        elif sub == '1': create_vendedor()
        elif sub == '2':
            nome = input("Nome: ")
            read_vendedor(nome)
        elif sub == '3':
            nome = input("Nome: ")
            update_vendedor(nome)
        elif sub == '4':
            nome = input("Nome: ")
            sob  = input("Sobrenome: ")
            delete_vendedor(nome, sob)

def menu_produto():
    while True:
        print("\n--- Produto ---")
        print("1-Create  2-Read  3-Update  4-Delete  V-Voltar")
        sub = input("Opção: ").strip()
        if sub == 'V': break
        elif sub == '1': create_produto()
        elif sub == '2':
            nome = input("Nome: ")
            read_produto(nome)
        elif sub == '3':
            nome = input("Nome: ")
            update_produto(nome)
        elif sub == '4':
            nome = input("Nome: ")
            delete_produto(nome)

def menu_compras():
    while True:
        print("\n--- Compras ---")
        print("1-Create  2-Read  3-Delete  V-Voltar")
        sub = input("Opção: ").strip()
        if sub == 'V': break
        elif sub == '1': create_compra()
        elif sub == '2':
            nome = input("Nome: ")
            read_compra(nome)
        elif sub == '3':
            nome = input("Nome: ")
            delete_compra(nome)

def menu_interno(token):
    email_logado, _ = verificar_sessao(token)
    print(f"\nBem-vindo, {email_logado}!")

    while True:
        print("\n===== MENU =====")
        print("1 - Usuário")
        print("2 - Vendedor")
        print("3 - Produto")
        print("4 - Compras")
        print("S - Sair / Logout")
        key = input("Opção: ").strip()

        if key == 'S':
            logout(token)
            print("Logout realizado.")
            break

        elif key == '1':
            menu_usuario(token)

        elif key == '2':
            menu_vendedor()

        elif key == '3':
            menu_produto()

        elif key == '4':
            menu_compras()

def menu_usuario(token):
    while True:
        print("\n--- Usuário ---")
        print("1-Create  2-Read  3-Listar  4-Update")
        print("5-Delete  6-Incluir Fav  7-Remover Fav")
        print("8-Ver Favorito  V-Voltar")
        sub = input("Opção: ").strip()

        if sub == 'V': break
        elif sub == '1': create_usuario()
        elif sub == '2':
            nome = input("Nome: ")
            read_usuario(nome)
        elif sub == '3': listar_usario()
        elif sub == '4':
            nome = input("Nome: ")
            update_usuario(nome)
        elif sub == '5':
            nome = input("Nome: ")
            sob  = input("Sobrenome: ")
            delete_usuario(nome, sob)
        elif sub == '6': incluir_fav()
        elif sub == '7': remover_fav()
        elif sub == '8': listar_fav()

def menu_login():
    while True:
        print("\n===== LOGIN =====")
        print("1 - Login")
        print("2 - Cadastro")
        print("S - Sair")
        key = input("Opção: ").strip()

        if key == 'S':
            print("Tchau Prof...")
            break

        elif key == '1':
            email = input("Email: ")
            senha = input("Senha: ")
            token, msg = login(email, senha)
            print(msg)

            if token:
                menu_interno(token)

        elif key == '2':
            username = input("Username: ")
            senha    = input("Senha: ")
            email    = input("Email: ")
            print(cadastrar(username, senha, email))
            print("Cadastro feito! Faça login para continuar.")

        else:
            print("Opção inválida.")

menu_login()