# Segurança e bloqueio

**SUPER + M** bloqueia a tela imediatamente. O ícone de bloqueio automático à esquerda da barra (depois de Uso de IA) e o controle na Central de controle ativam ou desativam juntas as etapas automáticas de inatividade. A Central de controle também tem um botão para bloquear a tela.

Em **Configurações > Área de trabalho > Tela de bloqueio**, o botão de edição ao lado do bloqueio automático abre **Tempos de inatividade**, onde você ajusta o tempo de cada etapa ou desative-a individualmente. O tempo é contado desde a última atividade. Cada etapa ativa precisa de um tempo maior que o da etapa ativa anterior. As alterações são salvas automaticamente enquanto as etapas estiverem em ordem. Se o bloqueio automático estiver desligado, os tempos salvos entram em vigor na próxima vez que ele for ligado.

Por padrão, telas compatíveis escurecem após 14 minutos, a sessão é bloqueada após 15 minutos, a tela desliga após 30 minutos e o computador suspende após uma hora. O brilho cai para cerca de 30% do nível anterior. Retomar a atividade ou desligar o bloqueio automático restaura o brilho anterior. Monitores externos sem controle de brilho DDC são ignorados. Com o bloqueio automático ligado, a sessão é bloqueada antes de suspender mesmo com a etapa de bloqueio por tempo desativada.

## Senha e autenticação alternativa

**Configurações > Usuários > Alterar senha** altera a senha da conta e mantém o chaveiro de login abrindo com ela. Impressão digital e Chave de segurança FIDO2 têm etapas próprias de cadastro e ativação. Uma chave de segurança FIDO2 é um dispositivo físico, não o leitor de impressão digital do notebook. Cadastre primeiro e depois ative a autenticação. O auxiliar faz backup das configurações do PAM; mantenha uma senha que funcione e uma forma de acessar um TTY.

Voltar à autenticação por senha restaura o acesso somente por senha. As mudanças afetam os serviços PAM compatíveis de bloqueio, login e sudo; exigem hardware compatível e os auxiliares instalados. A autenticação por impressão digital pode atrasar brevemente a solicitação de senha. Ler esta página não altera o PAM.

## Pedidos da senha de administrador

Quando um aplicativo ou o próprio Eitr precisa de permissões de administrador (instalar programas, alterar configurações do sistema), um pedido de senha no tema da barra cobre a tela que você está usando. Ele mostra quem está pedindo, qual conta se autentica (com uma escolha quando mais de uma pode) e Detalhes do pedido com a ação do polkit. Enter autentica; Esc ou Cancelar recusa; clicar fora do pedido não faz nada. Uma senha errada mostra um erro e permite tentar de novo. Vários pedidos esperam a vez, um de cada vez. A senha vai direto para o sistema e nunca é salva nem registrada.

Se a barra não conseguir oferecer esse pedido logo após o login, a janela de senha do KDE assume durante a sessão, para que os pedidos de administrador continuem funcionando.

## Firewall

Novas instalações começam com o firewall ativo. Ele recusa conexões de entrada, exceto respostas a conexões iniciadas pelo computador, descoberta de nomes locais e os aplicativos de compartilhamento instalados pelo Eitr: KDE Connect (portas 1714-1764) e LocalSend (53317). Máquinas virtuais e contêineres no computador continuam podendo acessá-lo, e o tráfego de saída nunca é filtrado. Se o SSH estiver ativo, ele também continua acessível.

**Configurações > Segurança > Proteção > Firewall** mostra o estado e permite alterá-lo após confirmação. Computadores configurados antes da existência do firewall começam com ele desativado. Para permitir conexões em outro aplicativo, adicione um arquivo em `/etc/eitr/firewall.d/`, como `game.nft`, contendo:

```
add rule inet eitr_firewall input udp dport 27015 accept
```

Depois, desligue o firewall e ligue-o novamente.

## Criptografia de disco e TPM

A criptografia do disco é uma escolha do instalador. Desbloqueio do disco por TPM pode adicionar um slot TPM2 a uma raiz LUKS2 existente e compatível; o instalador não faz esse cadastro automaticamente. Guarde a senha/chave de recuperação offline, nunca em capturas de tela ou arquivos do repositório. Mudanças no firmware ou no Secure Boot podem exigir a senha no próximo boot.

Leia [Recuperação e snapshots](handbook:recovery) antes de alterar a autenticação ou o TPM. [Secure Boot](handbook:secure-boot) é um procedimento manual avançado: o EITR não cadastra chaves no firmware nem assina arquivos de boot por você. Um erro pode impedir o boot e, em alguns equipamentos, até o acesso à configuração do firmware.

## Contas de usuário

**Configurações > Usuários > Criar usuário…** cria um acesso separado. Informe o nome de usuário, nome completo opcional, tipo de conta e senha; revise os dados e pressione Enter para criar. Esc cancela antes de aplicar. Contas padrão não podem usar sudo; administradores entram no grupo wheel e recebem uma regra sudo protegida por senha.

A nova pasta pessoal não contém arquivos da sua conta. No primeiro login no Hyprland pelo UWSM, o Eitr executa a configuração de desktop por usuário do instalador e adota a estrutura do pacote com a identidade do novo usuário. A configuração do shell pode precisar de internet. Se falhar, o marcador permanece para o próximo login; após o sucesso, não se repete. Falhas na criação deixam a conta incompleta bloqueada e expirada para revisão manual.

Administradores veem as abas **Usuários** e **Gerenciar** em Configurações > Usuários; contas padrão veem apenas a lista de usuários. Um Administrador pertence ao grupo wheel e tem uma regra sudo do Eitr; uma conta Padrão não tem nenhum dos dois. Gerenciar permite criar contas, mudar seu tipo, definir a senha de outra conta e remover contas. Cada ação abre uma folha de confirmação e depois um terminal de tarefa: Enter continua e Esc cancela. A redefinição pede a nova senha duas vezes no terminal; o chaveiro de login da outra conta não pode ser atualizado e mantém a senha antiga. Para sua própria conta, use Alterar senha em Usuários. A remoção mantém a pasta pessoal por padrão; escolha Excluir pasta pessoal para apagar seus arquivos. Você não pode remover sua própria conta, uma conta com sessão ativa ou o último administrador; este também não pode ser rebaixado. Apenas contas humanas (UID 1000–65533) podem ser gerenciadas. A lista é atualizada quando você retorna do terminal.

Contas cujo grupo principal é wheel não podem ser rebaixadas aqui; altere primeiro o grupo principal pela administração manual.

## Fotos de perfil

Configurações > Usuários lista cada conta deste PC. Clique ali na sua foto para alterá-la, ou use o ícone de lixeira abaixo dela para removê-la. Veja [Configurações](handbook:system) para escolher uma imagem e ajustar o recorte. A Central de controle apenas exibe a foto.
