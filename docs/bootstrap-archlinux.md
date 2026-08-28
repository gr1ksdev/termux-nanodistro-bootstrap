# Bootstrap nanominimal com Arch Linux ARM

O artefato `dist/bootstrap-aarch64-archlinux-nanominimal.zip` incorpora o
backup `archlinux-aarch64-stable.tar.zst`, gerado no Termux pelo
`proot-distro`. O `proot-distro` é usado apenas para preparar o backup; ele não
faz parte do bootstrap final.

O backup atual possui a estrutura `archlinuxarm/rootfs`. Na primeira execução,
`bin/login` o extrai em `$PREFIX/var/lib/archlinuxarm-nano`, remove o arquivo
compactado após validar o rootfs e inicia diretamente o Bash do Arch por meio
de `proot`.

O backup atual não contém usuário interativo comum nem `sudo`. Por isso, o
login inicial é feito como `root`. Caso um usuário com UID a partir de 1000 e
diretório em `/home` seja criado antes de um backup futuro, ele será escolhido
automaticamente.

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
  dist/bootstrap-aarch64-debian-ultraminimal.zip \
  archlinux-aarch64-stable.tar.zst \
  dist/bootstrap-aarch64-archlinux-nanominimal.zip \
  --container archlinuxarm \
  --distribution "Arch Linux ARM" \
  --backup-name share/bootstrap/archlinux-aarch64-stable.tar.zst
```

Validação estrutural offline:

```sh
python3 tests/test-nanominimal.py \
  dist/bootstrap-aarch64-archlinux-nanominimal.zip
```
