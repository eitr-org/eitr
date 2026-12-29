# Modo janela

![Modo janela](assets/windowed.png)

**Configurações > Área de trabalho > Janelas > Layout das janelas > Modo janela**

Selecione os números das áreas que devem continuar em ladrilhos. Escolher Ladrilhos ou Rolagem desativa o modo janela em todas as áreas. Se apenas algumas usarem o modo janela, seus números aparecerão abaixo do seletor. No Walker, abra Opções do modo janela para acessar os mesmos controles.

SUPER + Ctrl + Shift + W alterna a área numerada atual. O Focus tem prioridade temporária.

Arraste a barra de título para mover a janela. Com SUPER, arraste com o botão esquerdo para mover ou com o direito para redimensionar, mesmo sem barra. Escolha Mac à esquerda ou Windows à direita. A partir dessa borda, os botões fecham, minimizam e maximizam. Clique duas vezes para maximizar ou restaurar. Uma janela maximizada ocupa a tela, e clicar em outra janela ainda a traz para a frente. Apps com moldura própria, como o Chrome, ficam sem barra extra e mostram os mesmos botões no mesmo lado da própria moldura. Em Ladrilhos e Rolagem, não mostram botões.

SUPER + Ctrl + M minimiza a janela. Clique no ícone do dock ou escolha a prévia para voltar à área original. O dock fica ativo enquanto alguma área usa o modo janela. A ocultação automática do dock independe da barra.

Se o plugin não corresponder ao Hyprland em execução, as barras voltarão na próxima atualização do Eitr. As preferências ficam em `$XDG_CONFIG_HOME/eitr/windowed.json`. Estes comandos ativam a área 2, consultam seu estado, ativam todas as áreas ou voltam ao mosaico.

```sh
eitr windowed on --workspace 2
eitr windowed status --workspace 2
eitr windowed on --desktop
eitr windowed off --desktop
```
