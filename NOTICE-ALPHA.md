# Alpha Acesso Remoto — fork do RustDesk

Este repositório é um fork do [RustDesk](https://github.com/rustdesk/rustdesk) (versão base 1.5.5),
licenciado sob a AGPL-3.0 (ver `LICENCE`). Mantido pela Alpha Comércio e Serviços Tecnológicos (Manaus - AM)
para uso com o servidor próprio do Alpha Control. Em cumprimento à AGPL, o código com as alterações
está público aqui.

## O que foi alterado em relação ao RustDesk original
- Nome do aplicativo: "AlphaAcesso" / "Alpha Acesso Remoto" (`libs/hbb_common/src/config.rs`,
  `Cargo.toml`, `flutter/windows/runner/Runner.rc`, `flutter/windows/runner/main.cpp`).
- Ícones e logotipo da Alpha (`res/`, `flutter/assets/icon.svg`, `flutter/windows/runner/resources/`).
- Servidor de ID/relay e chave pública fixos no binário: `alphacontrol.alphamanaus.com.br`
  (`RENDEZVOUS_SERVERS` e `RS_PUB_KEY` em `libs/hbb_common/src/config.rs`). O cliente não usa os
  servidores públicos do RustDesk.
- `libs/hbb_common` deixou de ser submodule e passou a fazer parte deste repositório.
- Fluxo de compilação reduzido à build Windows x86_64 (`.github/workflows/alpha-build.yml`,
  acionado por `alpha-tag.yml` em tags `alpha-*`). Os fluxos automáticos do projeto original
  (nightly, CI de pull request, F-Droid etc.) foram removidos.

## Como gerar uma versão
Subir uma tag `alpha-<versão>` (ex.: `alpha-1.5.5-1`). O GitHub Actions publica o EXE autoextraível
e o MSI na release da tag. Instalação nos PCs: ver `alpha-control/scripts/instalar-rustdesk.ps1`.
