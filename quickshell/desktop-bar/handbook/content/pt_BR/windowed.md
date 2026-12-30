# Modo janela

![Modo janela](assets/windowed.png)

**Configurações > Área de trabalho > Janelas > Layout das janelas > Modo janela**

Selecione os números das áreas que devem continuar em ladrilhos. Escolher Ladrilhos ou Rolagem desativa o modo janela em todas as áreas. Se apenas algumas usarem o modo janela, seus números aparecerão abaixo do seletor. No Walker, abra Opções do modo janela para acessar os mesmos controles.

SUPER + Ctrl + Shift + W alterna a área numerada atual. O Focus tem prioridade temporária.

Arraste uma borda para redimensionar uma janela flutuante ou em mosaico. Arraste a barra de título para mover a janela. Com SUPER, arraste com o botão esquerdo para mover ou com o direito para redimensionar, mesmo sem barra. Escolha Mac à esquerda ou Windows à direita. A partir dessa borda, os botões fecham, minimizam e maximizam. Clique duas vezes para maximizar ou restaurar. Uma janela maximizada ocupa a tela, e clicar em outra janela ainda a traz para a frente. Apps com moldura própria, como o Chrome, recebem a mesma barra de título, e os próprios botões ficam ocultos em todos os layouts.

Arraste até a borda esquerda, direita ou inferior para ocupar metade da tela, ou até um canto para ocupar um quarto. Solte quando vir a prévia. No topo, solte sobre uma área da barra de layouts. Se soltar fora, a janela fica onde você a deixou. Arraste a janela encaixada para recuperar o tamanho anterior. Se uma janela encaixada já ocupa essa metade, o lado se divide: a nova janela fica com o quarto de cima ou de baixo, conforme onde você soltar, e a outra vai para o quarto restante.

O assistente de encaixe sugere outras janelas da mesma área de trabalho para cada espaço livre. Clique em uma ou use as setas e Enter. Pressione Esc ou clique fora para encerrar. Esc também cancela o encaixe enquanto você arrasta.

SUPER + Esquerda / Direita / Baixo ocupa a metade correspondente. SUPER + Cima maximiza ou restaura. Os três controles de encaixe ao arrastar, barra superior e sugestões vêm ativados. O encaixe exige uma versão compatível do plugin de barra de título.

SUPER + Ctrl + M minimiza a janela. Clique no ícone do dock ou escolha a prévia para voltar à área original. O dock fica ativo enquanto alguma área usa o modo janela. A ocultação automática do dock independe da barra.

Se o plugin não corresponder ao Hyprland em execução, as barras voltarão na próxima atualização do Eitr. As preferências ficam em `$XDG_CONFIG_HOME/eitr/windowed.json`. Estes comandos ativam a área 2, consultam seu estado, ativam todas as áreas ou voltam ao mosaico.

```sh
eitr windowed on --workspace 2
eitr windowed status --workspace 2
eitr windowed on --desktop
eitr windowed off --desktop
```
