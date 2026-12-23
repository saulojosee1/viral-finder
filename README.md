# Viral Finder · Emagrecimento 50+

Busca vídeos em inglês e espanhol para orientar pautas em português. Os temas abaixo são prioridades editoriais. O relatório diário mostra quais deles ganharam tração na amostra de canais jovens.

| Subnicho | Pergunta para o roteiro |
|---|---|
| Emagrecimento e manutenção | O que ajudou as pessoas a manter o peso depois de um ano? |
| Gordura abdominal e visceral | O que uma mudança na medida da cintura revela? |
| Peso na menopausa | O que muda na distribuição de gordura nessa fase? |
| Alimentação e saciedade | Como comparar a saciedade de dois cafés da manhã com diferentes teores de fibra? |
| Caminhada e movimento | Qual foi a frequência de caminhada estudada e como encaixá-la na semana? |
| Sono e apetite | O estudo mediu fome, consumo de alimentos ou peso? |
| Preservação muscular | Como distinguir perda de gordura e perda de massa magra depois dos 60? |
| Saúde metabólica | Como interpretar glicemia, resistência à insulina e gordura no fígado após os 50? |

## Triagem

A busca usa termos mais curtos nos dois idiomas. A classificação separa três grupos.

- **Alta compatibilidade** reúne títulos sobre peso ou gordura com sinais de público 50+ e ciência.
- **Oportunidades** inclui os demais títulos sobre peso ou gordura.
- **Temas complementares** inclui saúde metabólica, controle da fome, jejum intermitente, GLP-1 e efeitos do cortisol sobre o sono ou apetite.

 Hipertrofia, ganho muscular e alguns formatos de desafio ficam de fora. A consulta e as tags não contam como evidência de tema.

O radar precoce e a lista de pautas priorizam, nesta ordem, categoria, novidade pelo ID do vídeo, indicação de 50+, menção científica e visualizações por dia. O título e os primeiros 350 caracteres da descrição fornecem os dois sinais intermediários. A afinidade média do subnicho soma até 60, 25 e 15 pontos pelos sinais de peso, idade e ciência. São heurísticas editoriais. Um vídeo pode ser relevante mesmo sem idade explícita.

Antes de produzir, localize o estudo original. Confira idade e perfil dos participantes, comparação, duração, efeito observado e limitações. Traduza o resultado em um exemplo cotidiano e explique até onde a evidência permite generalizar.

## Critérios e execução

- Vídeo de pelo menos 8 minutos. Canal com até 180 dias, sem exceções.
- Validados em até 21 dias com 10 mil visualizações e 800 por dia, no mínimo.
- Potencial em até 3 dias com 3 mil visualizações, mil por dia e pelo menos 1,5 vez o número de inscritos. Com zero inscritos a razão é dispensada. Com inscritos ocultos são necessárias 5 mil visualizações.
- 48 consultas de busca por execução, divididas entre dois idiomas, duas faixas de duração e as duas janelas.

Use Python 3.11 e instale as dependências com `pip install -r requirements.txt` e rode `python -m unittest -v` para testar sem chave. Para uma coleta, instale as dependências com `pip install -r requirements.txt`, configure a variável de ambiente `YOUTUBE_API_KEY` e execute `python main.py`. Abra `reports/index.html`.

O workflow em `.github/workflows/viral-finder.yml` usa o segredo `YOUTUBE_API_KEY` e publica no GitHub Pages diariamente às 08h de Brasília. Também aceita execução manual pelo GitHub Actions.

## Histórico e limites

Cada ID de vídeo encontrado nos relatórios dos vídeos ainda dentro da janela de 21 dias recebe a indicação “Já apareceu”. A classificação por novidade vale para as listas de pautas e o radar precoce. Outliers continuam ordenados pela razão entre visualizações e inscritos.

Uma falha da API ou uma busca sem vídeos qualificados preserva a página anterior. Se a página já estiver vazia e a cota acabar, o robô tenta reconstruí-la a partir dos títulos de vídeos recentes do histórico, com aviso visível e sem registrar uma coleta nova.
