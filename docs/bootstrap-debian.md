# Bootstrap nanominimal com Debian direto

O artefato mais recente é
`dist/debian/bootstrap-aarch64-debian-nanominimal.zip`. Ele mantém no lado Termux
somente o necessário para extrair e executar um Debian ARM64 com `proot`:
Dash, `proot`, GNU tar, zstd e suas bibliotecas. Não instala nem executa o
`proot-distro`.

O ponto de entrada restaurado está em `overlay/bin/login`. Na primeira
abertura ele:

1. extrai `share/bootstrap/debian-aarch64-stable.tar.zst` para
   `$PREFIX/var/lib/debian-nano/debian/rootfs`;
2. valida se o rootfs contém Bash e apaga o backup após o sucesso;
3. se não houver usuário comum, oferece a criação de um usuário e senha;
4. escolhe o primeiro usuário interativo existente em `/home` (ou `root`);
5. cria uma regra de sudo com senha para esse usuário, quando aplicável;
6. inicia diretamente o shell de login do Debian por meio de `proot`.

O second stage do Termux é deliberadamente um no-op, pois o nanominimal não
possui gerenciador de pacotes nem Bash no ambiente externo ao Debian.

## Shell Termux para recuperação

Para desativar permanentemente o login automático:

```sh
touch ~/.disable-debian-autologin
```

Para ignorá-lo somente em uma execução:

```sh
TERMUX_DEBIAN_AUTOLOGIN=0 login
```

O shell de recuperação é o Dash do bootstrap. Remova o marcador para reativar
o Debian:

```sh
rm ~/.disable-debian-autologin
```

## Recriar o artefato

```sh
python3 scripts/build-nanominimal.py \
  dist/debian/bootstrap-aarch64-debian-ultraminimal.zip \
  debian-aarch64-stable.tar.zst \
  dist/debian/bootstrap-aarch64-debian-nanominimal.zip
```

O comando valida o ZIP e imprime seu SHA-256. O conteúdo reconstruído possui
os mesmos 96 membros do artefato preservado; metadados de data e, portanto, o
hash final podem mudar entre construções.
