# Bootstrap nanominimal com Arch Linux ARM

O artefato `dist/archlinux/bootstrap-aarch64-archlinux-nanominimal.zip` incorpora o
backup `archlinux-aarch64-stable.tar.zst`, gerado no Termux pelo
`proot-distro`. O `proot-distro` é usado apenas para preparar o backup; ele não
faz parte do bootstrap final.

O backup atual possui a estrutura `archlinuxarm/rootfs`. Na primeira execução,
`bin/login` o extrai em `$PREFIX/var/lib/archlinuxarm-nano`, remove o arquivo
compactado após validar o rootfs e inicia diretamente o Bash do Arch por meio
de `proot`.

O runtime monta automaticamente o armazenamento compartilhado do Android em
`/mnt/shared` e a home externa do aplicativo em `/mnt/nanodistro-host`, quando
esses caminhos estão acessíveis ao aplicativo.

Se o backup não contiver usuário interativo comum, a primeira execução pergunta
um nome de usuário e senha e cria a conta automaticamente. Caso contrário, o
primeiro usuário com UID a partir de 1000 e diretório em `/home` será escolhido.

## Shell de recuperação

Para ignorar temporariamente o login automático:

```sh
TERMUX_ARCHLINUX_AUTOLOGIN=0 login
```

Para desativá-lo persistentemente:

```sh
touch ~/.disable-archlinux-autologin
```

## Recriar o artefato

```sh
python3 scripts/build-nanominimal.py \
  dist/debian/bootstrap-aarch64-debian-ultraminimal.zip \
  archlinux-aarch64-stable.tar.zst \
  dist/archlinux/bootstrap-aarch64-archlinux-nanominimal.zip \
  --container archlinuxarm \
  --distribution "Arch Linux ARM" \
  --backup-name share/bootstrap/archlinux-aarch64-stable.tar.zst
```

Validação estrutural offline:

```sh
python3 tests/test-nanominimal.py \
  dist/archlinux/bootstrap-aarch64-archlinux-nanominimal.zip
```
