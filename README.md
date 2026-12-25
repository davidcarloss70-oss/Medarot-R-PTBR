# Medabot R (Medarot R) • PS1 em português brasileiro

**Versão de teste para a edição japonesa SLPS-02414.** Tradução de fã de [davidcarloss70-oss](https://github.com/davidcarloss70-oss), com tradução, programação e testes assistidos pelo Claude. Feita a partir do japonês.

[Baixar o patch PPF3](https://github.com/davidcarloss70-oss/Medarot-R-PTBR/raw/refs/heads/main/Patches/MedabotR-PTBR.ppf)

![Título](Testes/titulo.png) ![Conversa](Testes/conversa.png)

![Medaluta](Testes/medaluta.png) ![Resultado](Testes/vitoria.png)

![Itens](Testes/itens.png) ![Mapa](Testes/mapa.png)

![Medanet](Testes/medanet.png) ![Senha](Testes/senha.png)

## Como jogar

1. O disco japonês tem 5 faixas (5 arquivos BIN e um CUE). Só a **faixa 1** muda. Confira o SHA-256 dela e faça uma cópia.
2. Aplique o patch uma vez à cópia da faixa 1, com um aplicador compatível com PPF3.
3. Mantenha as faixas 2 a 5 e o CUE originais na mesma pasta, com os mesmos nomes de arquivo.
4. Abra o CUE no emulador e comece um jogo novo, sem carregar estado salvo.

| Faixa 1 (56.643.216 bytes) | SHA-256 |
|---|---|
| Original | `0dd01b304221acada29fd263a3777959d9491190e885d1c8ff2f866ac027d732` |
| Traduzida | `3cf3dbd4ee5b0c884c8eb38a2eb27420163c863cd182907e3ca7ef3ab6cce36f` |

O repositório não inclui o jogo: é preciso ter o seu próprio disco.

## O que está traduzido

- Todas as falas da história (capítulos 0 a 9), com fonte nova de largura variável, acentos e quebra de linha por palavra.
- Menus, Medawatch, itens, lojas, Medanet, senha, trocas, mensagens do Memory Card e textos das lutas.
- Nomes de peças, medalhas, golpes, Medaforças, Medabots e adversários.
- Teclado de nomes em letras latinas.
- Imagens com texto: título, mapa, previsão do tempo, painéis de fim de luta, fichas, botões e ingressos.
- Placas e cartazes em 31 cenários.

## Termos

Medabot, Medalutador, **Medaluta** (a luta), Medawatch, Medaforça, Tinpet. Não foi possível confirmar todos os nomes usados na dublagem brasileira do desenho; correções são bem-vindas.

## O que ficou como no original

- Marcas: logotipo da revista Comic BomBom na abertura e a palavra "MEDAROT" nas molduras, nos robôs e no filme.
- Três emblemas em ideograma pintados no corpo de robôs, como o do robô ninja.
- Não encontrei falas gravadas: pela análise do áudio, só há música e efeitos.

## Testado em emulador

**Correção de 25/12/2026:** a primeira versão travava no logo do PlayStation no DuckStation e em aparelhos que usam o BIOS original. Se você baixou antes, aplique o patch novo no disco japonês original. Nesta versão, no DuckStation, foram conferidos a abertura, o menu e o começo de um jogo novo. Os demais itens abaixo foram testados no PCSX ReARMed; salvar e carregar no DuckStation também funcionaram.

**Segunda correção do mesmo dia:** na batalha, a primeira linha do menu saía embaralhada e nomes com mais de 8 letras sumiam no DuckStation. A gangue RubberRobo passou a se chamar Gangue Robô de Borracha.

Abertura, começo da história, menus, itens, loja, Medanet, senha, mapa, salvar e carregar no Memory Card, e lutas inteiras com vitória e derrota.

**Ainda não testado:** o jogo do começo ao fim, trocas e lutas entre dois jogadores com dois Memory Cards, e aparelho real. A maior parte das falas depois do começo foi conferida só no texto, e as placas de vários cenários só na prévia gerada.

## Montar a partir do código

Precisa de Windows e de Python com Pillow e numpy.

1. Coloque os 5 BIN e o CUE originais em `ROM/`, com os nomes `Medarot R (Japan) (Track 1).bin` a `(Track 5).bin`.
2. Entre em `Ferramentas` e rode `python compilar.py teste`. O disco sai em `Edicoes/teste/`.
3. Para gerar o patch, rode `python patch.py`.

## Para quem for mexer

As falas ficam em `Textos/capN.txt` (`número texto`): `/` quebra a linha, `|` troca de página, `%` é o nome do jogador e `$` o do Medabot. Menus e lutas ficam em `mapa.txt`, `oficina.txt`, `batalha.txt` e `sistema.txt` (`endereço texto`). As imagens são desenhadas por `Ferramentas/imagens.py` e `Ferramentas/cenarios.py`.
