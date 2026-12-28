# Metal Max 3 Upgraded

[English](README.md) · [日本語](README.ja.md) · **Português**

Mod de jogabilidade não oficial para **Metal Max 3** (Nintendo DS). Funciona com o jogo japonês original, com a versão em inglês e com a versão brasileira.

## Download

**[Baixar o instalador para Windows](https://github.com/KernellTozi/metal-max-3-upgraded/releases/latest/download/METAL_MAX_3_UPGRADED_Installer.exe)** (15 MB) · [Todos os arquivos](https://github.com/KernellTozi/metal-max-3-upgraded/releases/latest)

![Janela do instalador](images/installer-pt.png)

## O que muda

**Controles**
- Segure B para correr, e ande na diagonal.
- Embarque nos veículos do dobro da distância.
- Segure L para o turbo, nas lutas e nas caixas de texto.
- Aperte R na luta para ligar ou desligar a velocidade 3x.
- Na mira de armas com alcance variável, L e R mudam o alcance.

**Telas**
- Menus e textos duas vezes mais rápidos.
- O HP do alvo escolhido aparece na luta.
- O sensor de perigo funciona desde o início.
- O menu de técnicas lembra a última que você usou.
- Procurar num lugar vazio mostra só um balão "...", mais rápido.
- As máquinas de venda vendem com um toque, e o sorteio delas roda em 3x.
- O lava-jato pergunta uma vez só.

**Novidades**
- **Atrair com isca:** técnica nova do protagonista, no nível 25. Escolha um monstro e traga-o até você.
- **Ken**, do Metal Max 2: Reloaded, pode ser recrutado no Bar do Nukka.
- A oficina de chassi pode reverter um chassi ao modelo original.
- Dá para chegar ao nível 999 só com experiência. O Rompe-limite, que ficou sem uso, virou Barra de ouro.
- Cada modificação de motor soma 0,10 t de carga e só 0,01 t de peso.
- A **Camuflagem protetora** fica ligada até você desligar. A pé ela não faz efeito, e volta sozinha quando você entra no veículo.

**Correção**
- Corrige uma trava do jogo original em lutas com muitos inimigos e tiros na tela.

Veja [o que mudou em cada versão](https://github.com/KernellTozi/metal-max-3-upgraded/releases).

![HP do alvo na luta](images/battle.png)

## Instalação

Você precisa de Windows de 64 bits e da sua própria ROM. **O jogo não está incluído.**

1. Abra o instalador. As bandeiras no canto superior mudam o idioma do programa inteiro.
2. Escolha o seu arquivo `.nds`. O instalador reconhece a versão e usa o patch certo.
3. Com **Nova instalação** selecionada, escolha a pasta e um dos modos:
   - **Instalação completa para Windows (recomendado):** baixa o emulador melonDS da página oficial, configura e cria um atalho na área de trabalho.
   - **Gerar apenas o jogo com o mod (.nds):** para outro emulador ou plataforma. Funciona sem internet.

Para jogar em português, a ROM precisa estar com a [nossa tradução PT-BR v1.1](https://github.com/KernellTozi/metal-max-3-pt-br). Aplique a tradução primeiro e o mod depois.

A sua ROM não é alterada. O Windows pode avisar que o programa é desconhecido, porque ele não tem assinatura digital. Se quiser, compare o arquivo com o [SHA-256](SHA256.txt) publicado aqui.

### Atualizar de uma versão anterior

Antes, salve dentro do jogo e feche o emulador.

1. Abra o instalador novo e clique em **Atualizar o jogo instalado**.
2. Escolha a sua ROM sem o mod e a pasta onde o jogo está instalado.
3. Clique em **Atualizar**. Só o jogo é trocado: o save, os controles, o melonDS e o atalho ficam como estão. O instalador ainda faz uma cópia de segurança do save, na mesma pasta.

Em português, a ROM sem o mod precisa estar com a tradução v1.1. Se a sua ainda é a 1.0.0, atualize a tradução primeiro.

Continue pelo save do próprio jogo: um save state do emulador, feito na versão anterior, pode travar. Se você usa a Camuflagem protetora e vem da versão 1.0.0, ligue-a mais uma vez.

### ROMs aceitas

O nome do arquivo não importa. O conteúdo precisa ser exatamente um destes:

| Versão | Tamanho (bytes) | CRC32 | SHA-256 |
| --- | --- | --- | --- |
| Japonesa original | 67.108.864 | `0FC508B3` | `a22662355b6437727de54cb9ffb06284b5b9eea9e62a9e7b99806440de062ff5` |
| Inglesa, Metal Dreamers v1.0 | 67.108.864 | `F6793E12` | `4c47388a075a2deee3cabd1e630e1968d844b51b0a29429e2743fa8ec00e3595` |
| Brasileira, [Kernell Tozi v1.1.0 ou v1.1.1](https://github.com/KernellTozi/metal-max-3-pt-br) | 66.897.300 | `11F52D61` | `13112a87968989f39d958afce63b77b9c9cce83fe59ae3bd9fbe93ac5784a9b2` |

### Outros sistemas

Na [página de download](https://github.com/KernellTozi/metal-max-3-upgraded/releases/latest) há também os patches em formato BPS, para um aplicador como o Flips. Use o da sua ROM:

| Patch | Aplicar na ROM | SHA-256 do resultado |
| --- | --- | --- |
| `METAL_MAX_3_UPGRADED_v1.1.1_JP.bps` | Japonesa | `f9b277a5d177735342b00d5573d2334fc7c0bca078ce48507a9f0fa7d1a638a3` |
| `METAL_MAX_3_UPGRADED_v1.1.1_ENG.bps` | Inglesa | `13e428926d8e71620a07409c95312938973d0b9fe24b209f916449c29cfd3f5e` |
| `METAL_MAX_3_UPGRADED_v1.1.1_BR.bps` | Brasileira | `151ed97092e3ee1e650ff8ee9506392400fc602719d45219cffa406dea0a254e` |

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
