# METAL MAX - UPGRADED

[English](README.md) · **日本語** · [Português](README.pt-BR.md)

『**メタルマックス3**』（ニンテンドーDS）の非公式ゲームプレイMODです。オリジナルの日本語版、英語版、ブラジル・ポルトガル語版に対応しています。

## ダウンロード

**[Windows用インストーラーをダウンロード](https://github.com/KernellTozi/metal-max-3-upgraded/releases/latest/download/METAL_MAX_UPGRADED_Installer.exe)**（15 MB） · [すべてのファイル](https://github.com/KernellTozi/metal-max-3-upgraded/releases/latest)

![インストーラーの画面](images/installer-ja.png)

## 変更点

**操作**
- Bボタンを押している間、走る。ななめ移動も可能
- Lボタンを押している間、戦闘と会話を早送り
- 戦闘中にRボタンで3倍速をオン・オフ
- 範囲可変の武器は、狙うときにL・Rで範囲を調整

**画面**
- メニューと文字表示が2倍の速さに
- 戦闘で、選んだ相手のHPを表示
- あぶないセンサーが最初から使える
- 特技メニューが最後に使った特技を記憶
- 何もない場所を調べると「…」のフキダシを表示

**追加要素**
- **囮よせ:** 主人公がレベル25で覚える特技。モンスターを選んでおびき寄せる
- 『メタルマックス2: リローデッド』の**ケン**が、ヌッカの酒場で仲間になる
- シャシー改造屋で、シャシーを原型に戻せる

![戦闘中の相手のHP表示（ブラジル・ポルトガル語版）](images/battle.png)

## インストール

64ビット版のWindowsと、ご自身のROMが必要です。**ゲーム本体は含まれていません。**

1. インストーラーを開きます。右上の国旗で、プログラム全体の言語が変わります。
2. `.nds` ファイルを選びます。バージョンを自動で判別し、対応するパッチを使います。
3. 保存先と、次のどちらかを選びます。
   - **Windows用フルインストール（おすすめ）:** 公式ページからmelonDSをダウンロードして設定し、デスクトップにショートカットを作成します。
   - **MOD適用済みのゲーム（.nds）だけを作成:** ほかのエミュレータや環境で遊ぶ場合に。インターネット接続は不要です。

元のROMは変更されません。デジタル署名がないため、Windowsが警告を表示することがあります。公開している[SHA-256](SHA256.txt)とファイルを照合できます。

### 対応しているROM

ファイル名は関係ありません。内容が次のどれかと完全に一致する必要があります。

| バージョン | サイズ（バイト） | CRC32 | SHA-256 |
| --- | --- | --- | --- |
| 日本語版（オリジナル） | 67,108,864 | `0FC508B3` | `a22662355b6437727de54cb9ffb06284b5b9eea9e62a9e7b99806440de062ff5` |
| 英語版（Metal Dreamers v1.0） | 67,108,864 | `F6793E12` | `4c47388a075a2deee3cabd1e630e1968d844b51b0a29429e2743fa8ec00e3595` |
| ブラジル・ポルトガル語版（[Kernell Tozi v1.0.0](https://github.com/KernellTozi/metal-max-3-pt-br)） | 66,897,300 | `AF7CEE5A` | `ad1b05f0aa4ce0e243c7468ee4f5270b6cf9a889c688e4a0d8cb6644ea30cfd6` |

### Windows以外の場合

[ダウンロードページ](https://github.com/KernellTozi/metal-max-3-upgraded/releases/latest)に、BPS形式のパッチもあります。Flipsなどで、お使いのROMに合うものを適用してください。

| パッチ | 適用するROM | 適用後のSHA-256 |
| --- | --- | --- |
| `METAL_MAX_UPGRADED_v1.0.0_JP.bps` | 日本語版 | `3eb9607113f7c2720c06838c6d9f9bb124c9e56fcb45587b874cafb00ff181d5` |
| `METAL_MAX_UPGRADED_v1.0.0_ENG.bps` | 英語版 | `7e9ac5a78f97acb5d978e9f29e36fe5e7efca7e3ded692637b58710d324714a1` |
| `METAL_MAX_UPGRADED_v1.0.0_BR.bps` | ブラジル・ポルトガル語版 | `1073f9ed875f1ad5b3b1086d4061462540cd6ba7985c1bf902060c35c638a1e4` |

## 注意点

- MODなしのセーブデータを引き継ぐには、`.sav` ファイルを新しいフォルダにコピーし、ゲームと同じ名前に変えてください。元のファイルは残しておいてください。
- ケンを仲間にしたあとのセーブデータは、MOD版でしか使えません。
- melonDS 1.1でテストしました。MOD適用後のゲームは64 MBを超えます。フラッシュカードと実機ではテストしていません。

問題を見つけたら、[Issue](https://github.com/KernellTozi/metal-max-3-upgraded/issues)でお知らせください。画面の画像と、お使いのバージョンがあると助かります。

## ソースコード

インストーラーは[GPL-3.0](LICENSE)のフリーソフトウェアです。コードは[`installer/`](installer)にあります。[ビルド方法](installer/README.md) · [第三者ライセンス](installer/licencas/THIRD_PARTY_NOTICES.md)

このライセンスの対象はインストーラーのコードです。パッチ、MOD、ゲームの商標と画像は対象外です。

## クレジット

- **Kernell Tozi:** MODの制作指揮、テスト、ブラジル・ポルトガル語翻訳。プログラムとインストーラーは人工知能（Claude）を使って制作しました。
- **Metal Dreamers:** ゲームの英語翻訳。同チームの著作物です。このMODとは関係ありません。
- **[melonDS](https://melonds.kuribo64.net/):** 独自のチームが開発しています。

ファンによる非営利の作品です。『メタルマックス3』『メタルマックス2: リローデッド』とその登場人物の権利は、各権利者に帰属します。販売や、ROMと一緒の配布はしないでください。
