# Informações, mídia e notificações

Os cartões de notificação mostram a data e a hora locais de chegada abaixo do título, tanto nos popups quanto no histórico. Esses horários são mantidos somente durante a sessão.

## Consultar informações do sistema

Abra Configurações > Sobre para ver versão do Eitr, codinome, canal, kernel e licença, além do processador, da placa de vídeo, da placa-mãe, da memória instalada e de cada unidade conectada com sua capacidade. A visão Sistema mostra seu perfil, o uso atual do hardware e a velocidade da rede (download e upload). Para detalhes de hardware, Uso de IA e clima, clique nos ícones da barra; o Walker também os encontra pelo nome.

**Hardware** mostra CPU, GPU, RAM e armazenamento da unidade que contém `/`; outros discos não entram nesse total. Dados de sensores ou GPU ausentes aparecem como indisponíveis. **Rede** vem por último: a conexão atual e a velocidade de download e upload dos adaptadores de rede, lidas só enquanto o painel está aberto. Um percentual fica laranja a partir de 75% e vermelho a partir de 90%; clique em uma seção para ver a barra e os detalhes.

Em Configurações > Sobre, escolha Emblema ou Runas em «Logo do Sobre» para alterar a página Sobre no terminal. A escolha fica salva neste computador e usa Emblema por padrão; ambos seguem a cor de destaque do tema atual.


**Uso de IA** detecta clientes instalados ou configurados. O uso em cache aparece primeiro; atualizar não inicia login nem conversas. São mostrados os limites de cada conta; os percentuais indicam a parte do limite já utilizada. Claude, Codex, Grok e Antigravity têm limites de plano legíveis (o Antigravity por grupo de modelos: Gemini, Claude & GPT e Argon); assistentes pagos por uso, como Copilot CLI, OpenCode, Pi ou Gemini CLI com chave de API, não aparecem.

Cada provedor detectado tem sua própria seção com plano, limites e erros. Clique no título para recolher ou expandir somente essa seção. Ao entrar, todas começam recolhidas e mantêm o estado durante a sessão. Listas longas rolam dentro da tela.

**Clima** usa a localização padrão e permite buscas temporárias por cidade. A escolha temporária termina ao fechar o painel. Escape limpa a busca antes de fechar; as unidades de temperatura seguem a localização, com uma unidade alternativa ao lado.

## Calendário e mídia

Clique no relógio ou na data para abrir o calendário. Ele mantém seis linhas de semanas e mostra o progresso do ano abaixo da grade. Navegue pelos botões anterior/próximo, Hoje, pelas setas ou por T. Se a barra estiver oculta, procure Calendário no Walker. Clique em um dia para ver seus lembretes abaixo da grade; o + ao lado do dia abre os planos dele ali mesmo, com um campo para adicionar um lembrete em um horário desse dia, e a seta de voltar retorna ao mês.

Clique no equalizador animado para abrir o painel Mídia: a capa cercada de barras que seguem o ritmo, a música, a letra, anterior/reproduzir/próximo e o avanço na faixa quando permitido. Role a letra sincronizada para ler adiante (durante a reprodução ela volta à linha cantada após três segundos; pausada, fica onde está) e clique em uma linha para ir até aquele trecho quando o reprodutor permitir. A linha cantada aparece em itálico na cor de destaque. Os controles e a barra de progresso ficam embaixo; enquanto a música toca, a parte reproduzida brilha e vibra como uma nota sustentada, soltando faíscas do marcador. Ele se oculta se não houver um reprodutor compatível e exclui reuniões reconhecidas. O equalizador da barra acompanha o áudio do sistema por um processo cava privado somente durante a reprodução e enquanto a faixa está visível. Arraste o equalizador para a esquerda para trocá-lo pela linha que está sendo cantada; arraste a linha para qualquer lado para trazê-lo de volta; pausar ou trocar de música a mantém. Letras online são uma configuração da Barra da área de trabalho (veja o capítulo Barra e espaços de trabalho).

Clique com o botão direito no equalizador ou na nota musical do Drop para visualizar os estilos, mudar o tamanho do indicador ou abrir o **Visualizador de música**. O botão esquerdo abre os detalhes da mídia.

## Notificações

**SUPER + N** ou o sino abre a central de notificações. As notificações são agrupadas por aplicativo. O cartão mais recente fica à frente da pilha; expanda-a para ver os anteriores. Você pode dispensar um cartão, limpar um grupo ou limpar tudo. Os popups também se empilham por aplicativo, com a mensagem mais recente à frente; passar o ponteiro pausa o tempo de exibição.

O selo no sino mostra a quantidade de notificações, até **99+**.

**SUPER + Alt + N** executa a ação principal da notificação mais recente (o mesmo que clicar nela) e **SUPER + Alt + Shift + N** a dispensa. Uma notificação repetida (mesmo app, título e texto) substitui a anterior e mostra um contador como ×3, em vez de empilhar outro cartão.

As notificações têm uma borda fina na cor de destaque do tema. As críticas usam o vermelho do tema; as de baixa prioridade ficam discretas, sem borda. Não perturbe oculta os popups sem apagar o histórico. O histórico permanece na memória durante recargas da configuração, mas não ao reiniciar o processo. O conteúdo das notificações não é salvo em logs.

Clicar em uma notificação executa a ação principal dela. Uma sem ação abre o app que a enviou: a janela dele ou, no herdr, o terminal com o herdr no espaço de trabalho e na aba que a notificação cita. Cada cartão mostra o ícone próprio do app quando existe; senão, o sino.

Quando uma notificação informa explicitamente um código de verificação, OTP ou PIN, o cartão oferece **Copiar código** para copiar os dígitos para a área de transferência sem copiar números de pedido, portas, preços, anos ou telefones. Quando o corpo contém um link `http://` ou `https://`, ele oferece **Abrir link** para abrir o primeiro link no navegador; outros esquemas URI são ignorados.

Os pop-ups aparecem em todas as telas. Desligue Pop-ups em todas as telas em Configurações > Notificações para mostrá-los apenas na tela principal. A mesma página tem Não perturbe e Notificações de falhas.
