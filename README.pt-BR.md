# Metal Max 3 Upgraded

[English](README.md) · [日本語](README.ja.md) · **Português**

Mod de jogabilidade não oficial para **Metal Max 3** (Nintendo DS). Funciona com o jogo japonês original, com a versão em inglês e com a versão brasileira.

## Download

**[Baixar o instalador para Windows](https://github.com/KernellTozi/metal-max-3-upgraded/releases/latest/download/METAL_MAX_3_UPGRADED_Installer.exe)** (15 MB) · [Todos os arquivos](https://github.com/KernellTozi/metal-max-3-upgraded/releases/latest)

![Janela do instalador](images/installer-pt.png)

## O que muda

**Controles**
- Segure B para correr, e ande na diagonal.
- Segure L para o turbo, nas lutas e nas caixas de texto.
- Aperte R na luta para ligar ou desligar a velocidade 3x.
- Na mira de armas com alcance variável, L e R mudam o alcance.

**Telas**
- Menus e textos duas vezes mais rápidos.
- O HP do alvo escolhido aparece na luta.
- O sensor de perigo funciona desde o início.
- O menu de técnicas lembra a última que você usou.
- Procurar num lugar vazio mostra só um balão "...", mais rápido.

**Novidades**
- **Atrair com isca:** técnica nova do protagonista, no nível 25. Escolha um monstro e traga-o até você.
- **Ken**, do Metal Max 2: Reloaded, pode ser recrutado no Bar do Nukka.
- A oficina de chassi pode reverter um chassi ao modelo original.

![HP do alvo na luta](images/battle.png)

## Instalação

Você precisa de Windows de 64 bits e da sua própria ROM. **O jogo não está incluído.**

1. Abra o instalador. As bandeiras no canto superior mudam o idioma do programa inteiro.
2. Escolha o seu arquivo `.nds`. O instalador reconhece a versão e usa o patch certo.
3. Escolha a pasta e um dos modos:
   - **Instalação completa para Windows (recomendado):** baixa o emulador melonDS da página oficial, configura e cria um atalho na área de trabalho.
   - **Gerar apenas o jogo com o mod (.nds):** para outro emulador ou plataforma. Funciona sem internet.

Para jogar em português, a ROM precisa estar com a [nossa tradução PT-BR v1.0.0](https://github.com/KernellTozi/metal-max-3-pt-br). Aplique a tradução primeiro e o mod depois.

A sua ROM não é alterada. O Windows pode avisar que o programa é desconhecido, porque ele não tem assinatura digital. Se quiser, compare o arquivo com o [SHA-256](SHA256.txt) publicado aqui.

### ROMs aceitas

O nome do arquivo não importa. O conteúdo precisa ser exatamente um destes:

| Versão | Tamanho (bytes) | CRC32 | SHA-256 |
| --- | --- | --- | --- |
| Japonesa original | 67.108.864 | `0FC508B3` | `a22662355b6437727de54cb9ffb06284b5b9eea9e62a9e7b99806440de062ff5` |
| Inglesa, Metal Dreamers v1.0 | 67.108.864 | `F6793E12` | `4c47388a075a2deee3cabd1e630e1968d844b51b0a29429e2743fa8ec00e3595` |
| Brasileira, [Kernell Tozi v1.0.0](https://github.com/KernellTozi/metal-max-3-pt-br) | 66.897.300 | `AF7CEE5A` | `ad1b05f0aa4ce0e243c7468ee4f5270b6cf9a889c688e4a0d8cb6644ea30cfd6` |

### Outros sistemas

Na [página de download](https://github.com/KernellTozi/metal-max-3-upgraded/releases/latest) há também os patches em formato BPS, para um aplicador como o Flips. Use o da sua ROM:

| Patch | Aplicar na ROM | SHA-256 do resultado |
| --- | --- | --- |
| `METAL_MAX_3_UPGRADED_v1.0.0_JP.bps` | Japonesa | `3eb9607113f7c2720c06838c6d9f9bb124c9e56fcb45587b874cafb00ff181d5` |
| `METAL_MAX_3_UPGRADED_v1.0.0_ENG.bps` | Inglesa | `7e9ac5a78f97acb5d978e9f29e36fe5e7efca7e3ded692637b58710d324714a1` |
| `METAL_MAX_3_UPGRADED_v1.0.0_BR.bps` | Brasileira | `1073f9ed875f1ad5b3b1086d4061462540cd6ba7985c1bf902060c35c638a1e4` |

## Bom saber

- Para continuar um save do jogo sem o mod, copie o arquivo `.sav` para a pasta nova e dê a ele o mesmo nome do jogo. Guarde uma cópia do original.
- Depois que o Ken entra na equipe, aquele save só funciona com o mod.
- O mod foi testado no melonDS 1.1. O jogo com o mod passa de 64 MB e não foi testado em flashcard nem no aparelho.

Achou um problema? [Abra uma issue](https://github.com/KernellTozi/metal-max-3-upgraded/issues), de preferência com uma captura de tela e a versão que você usa.

## Código aberto

O instalador é livre, sob a licença [GPL-3.0](LICENSE), e o código está em [`installer/`](installer). [Como compilar](installer/README.md) · [Licenças de terceiros](installer/licencas/THIRD_PARTY_NOTICES.md)

A licença vale para o código do instalador. O mod e os patches seguem as [regras de uso](#regras-de-uso). As marcas e a arte do jogo pertencem aos seus donos.

## Regras de uso

Você pode fazer o seguinte sem pedir antes, desde que respeite as condições abaixo:

- Modificar este mod e publicar sua própria versão.
- Incluí-lo em projetos de tradução.
- Usá-lo como base para mods de outros jogos.
- Compartilhar de graça em sites, fóruns e redes sociais.
- Usar o instalador nos seus projetos. O código dele é aberto, sob a GPL-3.0: você pode estudar, modificar e adaptar para outros jogos.

**Condições**

1. **Só para uso não comercial.** É estritamente proibido vender este mod, versões derivadas dele ou ROMs que o contenham, direta ou indiretamente. Isso inclui mini consoles, cartões de memória, mídias físicas, serviços pagos e pacotes comerciais. O mod deve sempre chegar de graça aos jogadores. Isso é inegociável.
2. **Transparência sobre IA.** Este projeto foi feito com a ajuda de inteligência artificial. Se você o usar em outro projeto, diga isso claramente na documentação e nas publicações. Não apresente essa parte como feita inteiramente à mão.
3. **Mantenha o projeto colaborativo.** Se publicar uma versão baseada neste mod, deixe públicos no GitHub os arquivos editáveis, os scripts e a documentação, para que outros possam estudar e melhorar. Não inclua a ROM nem arquivos extraídos do jogo. As versões derivadas devem seguir estas mesmas condições.
4. **Dê os créditos.** Metal Max 3 Upgraded, de Kernell Tozi, desenvolvido com a ajuda de inteligência artificial.
5. **Respeite os direitos de terceiros.** Estas permissões cobrem só as contribuições originais deste projeto, e não o jogo original, suas marcas e recursos, nem o trabalho de outras pessoas. Compartilhe só patches e arquivos que você tenha permissão para publicar.

O código do instalador segue a [GPL-3.0](LICENSE), e não estas condições, mas o mod que vai dentro dele continua seguindo estas regras.

## Créditos

- **Kernell Tozi:** direção do mod, testes e tradução PT-BR. Programação e instalador feitos com inteligência artificial (Claude).
- **Metal Dreamers:** tradução do jogo para inglês, que é trabalho e propriedade da equipe. Este mod não tem ligação com ela.
- **[melonDS](https://melonds.kuribo64.net/):** mantido por sua própria equipe.

Trabalho de fã, sem fins lucrativos. Metal Max 3, Metal Max 2: Reloaded e seus personagens pertencem aos seus donos. Não venda nem distribua junto com a ROM.
