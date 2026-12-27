"""Todos os textos do instalador, em inglês, japonês e português. As mensagens andam pelo programa como (chave, valores): só viram texto na
janela, e por isso mudam de idioma a qualquer momento."""

LANGUAGES = {'en': 'English', 'ja': '日本語', 'pt': 'Português'}


class Problem(ValueError):
    """Motivo para parar, como chave de TEXTS. str() sai em inglês."""

    def __init__(self, key, **values):
        self.key, self.values = key, values
        super().__init__(say('en', key, **values))


def say(language, key, **values):
    text = TEXTS[key][tuple(LANGUAGES).index(language)]
    return text.format(**values) if values else text


# chave: (inglês, japonês, português)
TEXTS = {
    'window': ('Metal Max 3 Upgraded — Installer', 'Metal Max 3 Upgraded — インストーラー', 'Metal Max 3 Upgraded — Instalador'),
    'subtitle': ('Gameplay mod for Metal Max 3 — v{version}', 'メタルマックス3 ゲームプレイMOD — v{version}', 'Mod de jogabilidade para Metal Max 3 — v{version}'),
    'start': ('Select your Metal Max 3 ROM to begin.', 'メタルマックス3のROMを選択してください。', 'Selecione a sua ROM de Metal Max 3 para começar.'),
    'ready': ('Ready to start.', '準備ができました。', 'Tudo pronto para começar.'),
    'choose': ('Browse…', '参照…', 'Escolher…'),
    'close': ('Close', '閉じる', 'Fechar'),
    'cancel': ('Cancel', 'キャンセル', 'Cancelar'),
    'more': ('More information', '詳しく見る', 'Mais informações'),
    'open_folder': ('Open folder', 'フォルダを開く', 'Abrir pasta'),
    'open_game': ('Play', 'ゲームを起動', 'Abrir jogo'),
    'go_full': ('Install', 'インストール', 'Instalar'),
    'go_rom': ('Create ROM', 'ROMを作成', 'Gerar jogo'),
    'go_resume': ('Resume', '再開', 'Retomar'),
    'go_done': ('Finish', '完了', 'Concluir'),

    'rom': ('Your Metal Max 3 ROM', 'メタルマックス3のROM', 'Sua ROM de Metal Max 3'),
    'rom_help': ('Original Japanese, English (Metal Dreamers v1.0) or Brazilian Portuguese (v1.1.0), in .nds format. The version is detected automatically.',
                 '日本語版（オリジナル）、英語版（Metal Dreamers v1.0）、ブラジル・ポルトガル語版（v1.1.0）の .nds ファイル。バージョンは自動で判別します。',
                 'Japonesa original, inglesa (Metal Dreamers v1.0) ou brasileira (v1.1.0), em formato .nds. A versão é reconhecida sozinha.'),
    'rom_files': ('Nintendo DS ROM', 'ニンテンドーDSのROM', 'ROM de Nintendo DS'),
    'all_files': ('All files', 'すべてのファイル', 'Todos os arquivos'),
    'folder': ('Destination folder', '保存先フォルダ', 'Pasta de destino'),
    'folder_help': ('Choose where to save the game. Your ROM is never changed.', 'ゲームの保存先を選んでください。元のROMは変更されません。',
                    'Escolha onde deseja salvar o jogo. A sua ROM não é alterada.'),
    'full': ('Full installation for Windows (recommended)', 'Windows用フルインストール（おすすめ）', 'Instalação completa para Windows (recomendado)'),
    'full_help': ('Downloads the official melonDS emulator (19 MB), sets it up and creates a desktop shortcut.',
                  '公式エミュレータ melonDS（19 MB）をダウンロードして設定し、デスクトップにショートカットを作成します。',
                  'Baixa o melonDS oficial (19 MB), configura o emulador e cria um atalho na área de trabalho.'),
    'only': ('Create only the modded game (.nds)', 'MOD適用済みのゲーム（.nds）だけを作成', 'Gerar apenas o jogo com o mod (.nds)'),
    'only_help': ('For use with another emulator or platform. Works offline.', 'ほかのエミュレータや環境で遊ぶ場合に。インターネット接続は不要です。',
                  'Para usar com outro emulador ou levar para outra plataforma. Funciona sem internet.'),

    'badge_empty': ('Waiting for a file.', 'ファイルを選択してください。', 'Aguardando arquivo.'),
    'badge_checking': ('Checking...', '確認中...', 'Verificando...'),
    'badge_invalid': ('✗ Incompatible file.', '✗ 対応していないファイルです。', '✗ Arquivo incompatível.'),
    'badge_JP': ('✓ Japanese ROM detected.', '✓ 日本語版のROMを検出しました。', '✓ ROM japonesa detectada.'),
    'badge_ENG': ('✓ English ROM detected (Metal Dreamers v1.0).', '✓ 英語版のROMを検出しました（Metal Dreamers v1.0）。',
                  '✓ ROM inglesa detectada (Metal Dreamers v1.0).'),
    'badge_BR': ('✓ Brazilian Portuguese ROM detected (v1.1.0).', '✓ ブラジル・ポルトガル語版のROMを検出しました（v1.1.0）。',
                 '✓ ROM brasileira detectada (v1.1.0).'),
    'found_JP': ('The mod for the original Japanese version will be applied. The game stays in Japanese. To play in English, start from the Metal Dreamers v1.0 ROM.',
                 'オリジナルの日本語版用のMODを適用します。',
                 'Será aplicado o mod da versão japonesa, e o jogo continua em japonês. Para jogar em português, aplique antes a nossa tradução PT-BR v1.1.0 '
                 'e selecione aqui a ROM já traduzida.'),
    'found_ENG': ('The mod for the English version will be applied. The English translation was made by the Metal Dreamers team, which is not affiliated with this mod.',
                  '英語版用のMODを適用します。英語翻訳は Metal Dreamers チームによるもので、同チームはこのMODとは関係ありません。',
                  'Será aplicado o mod da versão inglesa. A tradução em inglês foi feita pela equipe Metal Dreamers, que não tem ligação com este mod.'),
    'found_BR': ('The mod for the Brazilian Portuguese version will be applied, on top of the PT-BR translation by Kernell Tozi.',
                 'ブラジル・ポルトガル語版用のMODを適用します。翻訳は Kernell Tozi によるものです。',
                 'Será aplicado o mod da versão brasileira, sobre a tradução PT-BR de Kernell Tozi.'),

    'bad_kind': ('Select an .nds file. If your ROM is inside a ZIP, 7z or RAR, extract it first.',
                 '.nds ファイルを選択してください。ZIP・7z・RARの場合は、先に解凍してください。',
                 'Selecione um arquivo .nds. Se a ROM estiver em ZIP, 7z ou RAR, extraia antes.'),
    'bad_read': ('The file could not be read. Check that it exists and can be opened.', 'ファイルを読み込めません。ファイルがあるか、開けるかを確認してください。',
                 'Não foi possível ler o arquivo. Confira se ele existe e se pode ser aberto.'),
    'bad_moved': ('The file changed during the check. Select it again.', '確認中にファイルが変更されました。もう一度選択してください。',
                  'O arquivo mudou durante a verificação. Selecione-o novamente.'),
    'bad_modded': ('This ROM already has Metal Max 3 Upgraded. Select the ROM without the mod.',
                   'このROMにはすでに Metal Max 3 Upgraded が適用されています。MOD適用前のROMを選択してください。',
                   'Esta ROM já está com o Metal Max 3 Upgraded. Selecione a ROM sem o mod.'),
    'bad_version': ('This is Metal Max 3, but not one of the three supported versions: the file was modified, trimmed, or is another version of a translation.',
                    'メタルマックス3ですが、対応している3つのバージョンではありません。改造・トリミングされているか、翻訳の別バージョンです。',
                    'É Metal Max 3, mas não é uma das três versões aceitas: o arquivo foi modificado, cortado ou é outra versão de uma tradução.'),
    'bad_old_br': ('This is an older version of the Brazilian Portuguese translation. Apply translation v1.1.0 to the Japanese ROM and select the new file.',
                   'ブラジル・ポルトガル語翻訳の古いバージョンです。日本語版のROMに翻訳 v1.1.0 を適用し、新しいファイルを選択してください。',
                   'Esta é uma versão anterior da tradução PT-BR. Aplique a tradução v1.1.0 na ROM japonesa e selecione aqui o jogo novo.'),
    'bad_game': ('This file is not a Metal Max 3 ROM.', 'メタルマックス3のROMではありません。', 'Este arquivo não é uma ROM de Metal Max 3.'),

    'missing': ('The mod files are missing. Download the complete installer again.', 'MODのファイルが見つかりません。インストーラーをもう一度ダウンロードしてください。',
                'Os arquivos do mod estão ausentes. Baixe novamente o instalador completo.'),
    'damaged': ('The mod files are incomplete or were modified. Download the installer again.',
                'MODのファイルが不完全か、変更されています。インストーラーをもう一度ダウンロードしてください。',
                'Os arquivos do mod estão incompletos ou foram modificados. Baixe novamente o instalador.'),
    'folder_exists': ('The destination folder already exists. Choose another place to keep what is in it.', '保存先フォルダはすでに存在します。中身を守るため、別の場所を選んでください。',
                      'A pasta de destino já existe. Escolha outro local para preservar o que está nela.'),
    'folder_parent': ('Choose a new folder inside an existing place.', '既存の場所の中に、新しいフォルダを指定してください。', 'Escolha uma pasta nova dentro de um local existente.'),
    'other_game': ('The game in this folder is not from this version of the mod. Choose a new folder.', 'このフォルダのゲームは、このバージョンのMODのものではありません。新しいフォルダを選んでください。',
                   'O jogo nessa pasta não é o desta versão do mod. Escolha uma pasta nova.'),
    'no_space': ('Not enough space at the destination. Free at least {size} MB.', '保存先の空き容量が足りません。{size} MB以上空けてください。',
                 'Espaço insuficiente no destino. Libere pelo menos {size} MB.'),
    'cancelled': ('Operation cancelled.', 'キャンセルしました。', 'Operação cancelada.'),
    'system': ('Windows reported an error: {detail}', 'Windowsのエラー: {detail}', 'O Windows informou um erro: {detail}'),

    'step_package': ('Checking the mod files...', 'MODのファイルを確認中...', 'Verificando os arquivos do mod...'),
    'step_rom': ('Checking your ROM...', 'ROMを確認中...', 'Verificando a sua ROM...'),
    'step_apply': ('Applying the mod...', 'MODを適用中...', 'Aplicando o mod...'),
    'step_game': ('Checking the modded game...', '作成したゲームを確認中...', 'Verificando o jogo com o mod...'),
    'step_download': ('Downloading melonDS...', 'melonDSをダウンロード中...', 'Baixando o melonDS...'),
    'step_setup': ('Setting up the emulator...', 'エミュレータを設定中...', 'Configurando o emulador...'),
    'step_shortcut': ('Creating the shortcut...', 'ショートカットを作成中...', 'Criando o atalho...'),
    'step_cancel': ('Cancelling...', 'キャンセル中...', 'Cancelando a operação...'),
    'done_full': ('Installation complete! Use the desktop shortcut to play.', 'インストールが完了しました！デスクトップのショートカットから遊べます。',
                  'Instalação concluída! Use o atalho na área de trabalho para jogar.'),
    'done_rom': ('Game created and checked. It is in the destination folder.', 'ゲームを作成し、確認しました。保存先フォルダにあります。', 'Jogo gerado e conferido. Ele está na pasta de destino.'),
    'resume_full': ('The game is already in this folder. Use Resume to install melonDS and the shortcut.', 'ゲームはすでにこのフォルダにあります。「再開」でmelonDSとショートカットを追加できます。',
                    'O jogo já está nessa pasta. Use Retomar para instalar o melonDS e o atalho.'),
    'resume_rom': ('The game is already in this folder. To create another one, choose another folder.', 'ゲームはすでにこのフォルダにあります。新しく作成するには、別のフォルダを選んでください。',
                   'O jogo já está nessa pasta. Para gerar outro, escolha outra pasta.'),
    'resume_hint': ('The game is saved in the folder. Use Resume to continue.', 'ゲームはフォルダに保存されています。「再開」で続けられます。', 'O jogo está salvo na pasta. Use Retomar para continuar.'),

    'net_redirect': ('The download was redirected outside the official GitHub.', 'ダウンロードが公式GitHub以外へ転送されました。', 'O download foi desviado para fora do GitHub oficial.'),
    'net_different': ('The downloaded melonDS is incomplete or differs from the official version. Try again.', 'ダウンロードしたmelonDSが不完全か、公式版と異なります。もう一度お試しください。',
                      'O melonDS baixado está incompleto ou difere da versão oficial. Tente novamente.'),
    'net_offline': ('melonDS could not be downloaded. Check your internet connection and try again.', 'melonDSをダウンロードできません。インターネット接続を確認して、もう一度お試しください。',
                    'Não foi possível baixar o melonDS. Confira a internet e tente novamente.'),
    'emulator_folder': ('The melonDS folder at the destination has no emulator in it. Move it elsewhere and try again.', '保存先のmelonDSフォルダにエミュレータがありません。別の場所へ移動して、もう一度お試しください。',
                        'A pasta melonDS que já está no destino não tem o emulador. Mova-a para outro lugar e tente novamente.'),
    'emulator_start': ('melonDS could not be started.', 'melonDSを起動できません。', 'Não foi possível iniciar o melonDS.'),
    'desktop': ('The desktop folder is not available.', 'デスクトップフォルダを利用できません。', 'A pasta da área de trabalho não está disponível.'),
    'shortcut_exists': ('There is already a shortcut with this name on the desktop. Move or rename it to continue.', '同じ名前のショートカットがデスクトップにあります。移動するか名前を変えてから続けてください。',
                        'Já existe um atalho com esse nome na área de trabalho. Mova ou renomeie o atalho anterior para continuar.'),

    'mod_title': ('What does the mod change?', 'MODの内容', 'O que o mod muda?'),
    'mod_text': (
        'Controls\n'
        '•  Hold B to run.\n'
        '•  Walk diagonally.\n'
        '•  Hold L for turbo, in battles and in text boxes.\n'
        '•  Press R in battle to turn 3x speed on or off.\n'
        '•  When aiming a weapon with adjustable range, L and R change the range.\n\n'
        'Interface\n'
        '•  Menus and text are twice as fast.\n'
        '•  The HP of the selected target is shown in battle.\n'
        '•  The danger sensor works from the start.\n'
        '•  The skill menu remembers the last skill used.\n'
        '•  Searching an empty spot shows a quick "..." balloon.\n'
        '•  Vending machines sell with a single press, and their prize draw runs at 3x speed.\n'
        '•  The car wash asks only once.\n\n'
        'New content\n'
        '•  Lure: a new skill for the main character at level 25. Choose a monster and bring it to you.\n'
        '•  Ken, from Metal Max 2: Reloaded, can be recruited at Nukka\'s Bar.\n'
        '•  The chassis shop can revert a chassis to its original model.\n'
        '•  Reach level 999 with experience alone.\n'
        '•  Each engine upgrade adds 0.10 t of load capacity and only 0.01 t of weight.\n'
        '•  The vehicle camouflage item stays on until you turn it off.\n\n'
        'Fix\n'
        '•  Fixes a crash of the original game in battles with many enemies and shots on screen.',
        '操作\n'
        '•  Bボタンを押している間、走る\n'
        '•  ななめ移動\n'
        '•  Lボタンを押している間、戦闘と会話を早送り\n'
        '•  戦闘中にRボタンで3倍速をオン・オフ\n'
        '•  範囲可変の武器は、狙うときにL・Rで範囲を調整\n\n'
        '画面\n'
        '•  メニューと文字表示が2倍の速さに\n'
        '•  戦闘で、選んだ相手のHPを表示\n'
        '•  あぶないセンサーが最初から使える\n'
        '•  特技メニューが最後に使った特技を記憶\n'
        '•  何もない場所を調べると「…」のフキダシを表示\n'
        '•  自動販売機はボタン1回で購入。抽選は3倍速\n'
        '•  洗車屋の確認は1回だけ\n\n'
        '追加要素\n'
        '•  囮よせ: 主人公がレベル25で覚える特技。モンスターを選んでおびき寄せる\n'
        '•  『メタルマックス2: リローデッド』のケンが、ヌッカの酒場で仲間になる\n'
        '•  シャシー改造屋で、シャシーを原型に戻せる\n'
        '•  経験値だけでレベル999まで上がる\n'
        '•  エンジンの改造1回ごとに、積載量+0.10t、重量は+0.01tだけ\n'
        '•  迷彩シールドは、自分で切るまで有効\n\n'
        '修正\n'
        '•  敵や弾が多い戦闘でゲームが止まる、オリジナル版の不具合を修正',
        'Controles\n'
        '•  Segure B para correr.\n'
        '•  Ande na diagonal.\n'
        '•  Segure L para o turbo, nas lutas e nas caixas de texto.\n'
        '•  Aperte R na luta para ligar ou desligar a velocidade 3x.\n'
        '•  Na mira de armas com alcance variável, L e R mudam o alcance.\n\n'
        'Telas\n'
        '•  Menus e textos duas vezes mais rápidos.\n'
        '•  O HP do alvo escolhido aparece na luta.\n'
        '•  O sensor de perigo funciona desde o início.\n'
        '•  O menu de técnicas lembra a última que você usou.\n'
        '•  Procurar num lugar vazio mostra só um balão "...", mais rápido.\n'
        '•  As máquinas de venda vendem com um toque, e o sorteio delas roda em 3x.\n'
        '•  O lava-jato pergunta uma vez só.\n\n'
        'Novidades\n'
        '•  Atrair com isca: técnica nova do protagonista, no nível 25. Escolha um monstro e traga-o até você.\n'
        '•  Ken, do Metal Max 2: Reloaded, pode ser recrutado no Bar do Nukka.\n'
        '•  A oficina de chassi pode reverter um chassi ao modelo original.\n'
        '•  Dá para chegar ao nível 999 só com experiência.\n'
        '•  Cada modificação de motor soma 0,10 t de carga e só 0,01 t de peso.\n'
        '•  A Camuflagem protetora fica ligada até você desligar.\n\n'
        'Correção\n'
        '•  Corrige uma trava do jogo original em lutas com muitos inimigos e tiros na tela.'),
    'melonds_title': ('Why melonDS?', 'melonDSを選んだ理由', 'Por que o melonDS?'),
    'melonds_text': (
        'melonDS is a free, open source Nintendo DS emulator in active development.\n\n'
        'It starts the game directly, without asking for BIOS files, and works in portable mode: the emulator, its settings and your saves all stay in the '
        'folder you choose, without touching any other melonDS on this computer.\n\n'
        'This mod was made and tested on it. That is why we chose melonDS as the reference emulator.\n\n'
        'The installer downloads version 1.1 from the official project page on GitHub and checks that the file is intact.\n\n'
        'If you prefer another emulator, use the option that creates only the modded game.',
        'melonDSは、現在も開発が続いている、無料でオープンソースのニンテンドーDSエミュレータです。\n\n'
        'BIOSファイルがなくてもゲームを直接起動でき、ポータブルモードで動作します。エミュレータ、設定、セーブデータはすべて選んだフォルダに保存され、'
        'パソコンにあるほかのmelonDSには影響しません。\n\n'
        'このMODはmelonDSで制作・テストしました。そのため、標準のエミュレータとして選んでいます。\n\n'
        'インストーラーは、GitHubの公式ページからバージョン1.1をダウンロードし、ファイルが正しいか確認します。\n\n'
        'ほかのエミュレータを使う場合は、ゲームだけを作成する項目を選んでください。',
        'O melonDS é um emulador de Nintendo DS gratuito, de código aberto e em desenvolvimento ativo.\n\n'
        'Ele abre o jogo direto, sem pedir arquivos de BIOS, e funciona em modo portátil: o emulador, as configurações e os seus saves ficam todos na pasta '
        'que você escolher, sem alterar outro melonDS que já exista no computador.\n\n'
        'Foi nele que este mod foi feito e testado. Por esses motivos, escolhemos o melonDS como emulador de referência.\n\n'
        'O instalador baixa a versão 1.1 direto da página oficial do projeto no GitHub e confere se o arquivo está íntegro.\n\n'
        'Se preferir outro emulador, use a opção que gera apenas o jogo com o mod.'),
    'roms_title': ('Which ROMs are supported?', '対応しているROM', 'Quais ROMs funcionam?'),
    'roms_text': (
        'The installer recognizes exactly three files, by their content. The file name does not matter:\n\n'
        '•  Japanese: the original game, unmodified\n    CRC32 {JP}\n'
        '•  English: Metal Dreamers translation v1.0\n    CRC32 {ENG}\n'
        '•  Brazilian Portuguese: Kernell Tozi translation v1.1.0\n    CRC32 {BR}\n\n'
        'Any change to the file, such as cheats, trimming or another patch, makes it a different ROM. Use a clean copy.',
        'インストーラーは、次の3つのファイルだけを内容から判別します。ファイル名は関係ありません。\n\n'
        '•  日本語版: 改造されていないオリジナルのゲーム\n    CRC32 {JP}\n'
        '•  英語版: Metal Dreamers 翻訳 v1.0\n    CRC32 {ENG}\n'
        '•  ブラジル・ポルトガル語版: Kernell Tozi 翻訳 v1.1.0\n    CRC32 {BR}\n\n'
        'チート、トリミング、ほかのパッチなどで変更されたファイルは、別のROMとして扱われます。変更のないROMを使ってください。',
        'O instalador reconhece exatamente três arquivos, pelo conteúdo. O nome do arquivo não importa:\n\n'
        '•  Japonesa: o jogo original, sem alterações\n    CRC32 {JP}\n'
        '•  Inglesa: tradução da equipe Metal Dreamers, v1.0\n    CRC32 {ENG}\n'
        '•  Brasileira: tradução de Kernell Tozi, v1.1.0\n    CRC32 {BR}\n\n'
        'Qualquer mudança no arquivo, como trapaças, corte ou outro patch, faz dele outra ROM. Use uma cópia limpa.'),
    'shortcut_text': ('Play Metal Max 3 with the UPGRADED mod', 'メタルマックス3をMOD「UPGRADED」で遊ぶ', 'Jogar Metal Max 3 com o mod UPGRADED'),
}
