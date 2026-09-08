# Bootstrap Termux nanominimal

Bootstrap AArch64 mínimo para iniciar diretamente uma distribuição Linux com
`proot`. O ambiente externo contém somente Dash, `proot`, tar, zstd e as
bibliotecas necessárias; Debian ou Arch Linux ARM ficam incorporados como um
backup preparado previamente com `proot-distro`.

O `proot-distro` é utilizado apenas durante a preparação da imagem. Ele não é
instalado nem executado no bootstrap final.

## Distribuições

| Distribuição | Artefato | Estado inicial |
|---|---|---|
| Debian AArch64 | `bootstrap-aarch64-debian-nanominimal.zip` | Seleciona usuário comum ou `root` |
| Arch Linux ARM AArch64 | `bootstrap-aarch64-archlinux-nanominimal.zip` | Backup atual inicia como `root` |

Consulte as instruções específicas:

- [Debian](docs/bootstrap-debian.md)
- [Arch Linux ARM](docs/bootstrap-archlinux.md)

## Como funciona

```mermaid
flowchart LR
    A[Aplicativo extrai o bootstrap] --> B[bin/login]
    B --> C{Rootfs já existe?}
    C -- não --> D[Extrai o backup .tar.zst]
    D --> E[Valida e remove o backup]
    C -- sim --> F[Seleciona o usuário]
    E --> F
    F --> G[Executa o shell da distro com proot]
```

Na primeira inicialização, `bin/login` extrai o backup em
`$PREFIX/var/lib/<container>-nano`, verifica se o rootfs possui Bash e apaga o
arquivo compactado. Nas inicializações seguintes, somente o login via `proot`
é executado.

O script procura o primeiro usuário interativo que tenha UID entre 1000 e
65533, diretório em `/home` e shell válido. Quando nenhum usuário corresponde,
o login é feito como `root`.

## Requisitos para construir

- Python 3.9 ou mais recente;
- um bootstrap Termux ultraminimal AArch64 compatível;
- um backup AArch64 criado pelo `proot-distro`;
- espaço livre suficiente para o ZIP temporário e o resultado.

Este projeto gera bootstraps somente para AArch64. Um rootfs de outra
arquitetura não funcionará sem emulação adicional.

## Construção

### Debian

```sh
python3 scripts/build-nanominimal.py \
  dist/debian/bootstrap-aarch64-debian-ultraminimal.zip \
  debian-aarch64-stable.tar.zst \
  dist/debian/bootstrap-aarch64-debian-nanominimal.zip
```

### Arch Linux ARM

```sh
python3 scripts/build-nanominimal.py \
  dist/debian/bootstrap-aarch64-debian-ultraminimal.zip \
  archlinux-aarch64-stable.tar.zst \
  dist/archlinux/bootstrap-aarch64-archlinux-nanominimal.zip \
  --container archlinuxarm \
  --distribution "Arch Linux ARM" \
  --backup-name share/bootstrap/archlinux-aarch64-stable.tar.zst
```

O builder preserva do ultraminimal apenas o runtime necessário, substitui o
second stage por um no-op, gera o login específico da distribuição, incorpora
o backup sem recomprimi-lo e imprime o SHA-256 do resultado.

## Testes

Validação estrutural, sem Android:

```sh
python3 tests/test-nanominimal.py \
  dist/debian/bootstrap-aarch64-debian-nanominimal.zip

python3 tests/test-nanominimal.py \
  dist/archlinux/bootstrap-aarch64-archlinux-nanominimal.zip
```

Essa validação confere a integridade do ZIP, os 96 membros esperados, os
binários essenciais e a ausência de Bash, `pkg` e `proot-distro` no ambiente
Termux externo. O teste final deve ser feito em um dispositivo Android, pois um
teste estrutural não reproduz todas as restrições do kernel e do linker do
Android.

## Recuperação

Se a distribuição não iniciar, o login automático pode ser ignorado para
abrir o Dash externo.

Debian:

```sh
TERMUX_DEBIAN_AUTOLOGIN=0 login
```

Arch Linux ARM:

```sh
TERMUX_ARCHLINUX_AUTOLOGIN=0 login
```

Também existem marcadores persistentes documentados nas páginas de cada
distribuição.

## Publicação no GitHub

Não adicione rootfs ou ZIPs compilados ao histórico Git. Além de serem
artefatos reproduzíveis, alguns ultrapassam o limite de tamanho por arquivo do
GitHub. Publique os ZIPs em uma **GitHub Release** e anexe também
`dist/debian/SHA256SUMS-nanominimal.txt`.

O repositório deve conter apenas fontes, documentação, overlays e testes. Os
artefatos esperados em uma Release são:

```text
debian/bootstrap-aarch64-debian-nanominimal.zip
archlinux/bootstrap-aarch64-archlinux-nanominimal.zip
debian/SHA256SUMS-nanominimal.txt
```

Para validar um download, execute no diretório que contém os arquivos:

```sh
cd dist/debian && sha256sum -c SHA256SUMS-nanominimal.txt
```

> Este não é um instalador para o aplicativo Termux oficial. O ZIP precisa ser
> consumido por um aplicativo ou processo de build compatível com o formato de
> bootstrap do Termux.

## Segurança

- O backup incorporado pode conter usuários, senhas, histórico e outros dados
  privados. Prepare-o a partir de um container dedicado e revise seu conteúdo.
- Não distribua senhas pessoais dentro da imagem.
- Para imagens compartilhadas, prefira `sudo` protegido por senha e evite
  regras `NOPASSWD`.
- Confira os hashes dos artefatos antes de publicar ou instalar.
