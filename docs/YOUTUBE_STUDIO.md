# YouTube agendado no YouTube Studio (sessão do PC)

O plano Free do Buffer não publica mais no YouTube (desde 12/2026). A nuvem continua produzindo os vídeos
em inglês e deixando-os no branch `midia`. A sessão do Claude no PC, que tem navegador, agenda esses vídeos no
YouTube Studio, 1 por dia, e marca no repositório o que já foi agendado.

## Uma vez só
```
pip install tzdata
```
(no Windows, dentro do venv do projeto; sem isso o Python não conhece os fusos horários)

## Todo dia
1. `git pull`
2. `python automacao/postagem/youtube_manual.py lista 7`: mostra os próximos vídeos, com data e hora, título e descrição.
3. `python automacao/postagem/youtube_manual.py baixar 7`: baixa esses vídeos em `youtube_upload/`, pasta que fica fora do git.
4. Para cada vídeo da lista, **em ordem**, no YouTube Studio do canal **It Was Supposed To Be Easy**:
   - **Criar → Enviar vídeos**, e escolher o arquivo de `youtube_upload/`;
   - **Título** e **Descrição** exatamente como a lista mostra;
   - **Público:** "Não, não é conteúdo para crianças";
   - **Conteúdo alterado ou sintético:** "Não" (decisão do dono do canal);
   - **Visibilidade → Programar**, com a data e a hora de Brasília que a lista mostra;
   - depois que o Studio confirmar o agendamento, rodar o comando `marcar` que aparece na lista:
     ele registra o agendamento **e apaga o vídeo do computador** (o YouTube já ficou com a cópia).
5. `git add automacao/postagem/fila.json`, depois `git commit -m "YouTube agendado no Studio"` e `git pull --rebase`, e por fim `git push`.
6. `python automacao/postagem/youtube_manual.py limpar`: apaga qualquer vídeo que tenha sobrado de um vídeo já agendado.
   Só baixe o lote do dia. Não guarde vídeos no PC: eles continuam no GitHub (branch `midia`) enquanto não são publicados.

## Regras
- Só agendar. Nunca curtir, comentar, responder nem mexer em outras configurações do canal.
- Não publicar na hora: sempre **Programar** para a data da lista. As partes da mesma série saem em dias seguidos.
- Se um vídeo não baixar, pule a série inteira e avise. Um vídeo fora de ordem estraga a série.
- Se o Studio mostrar algum aviso de restrição ou de verificação, pare e avise o dono do canal.
