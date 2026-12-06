# Worker ComfyUI

Execute em máquina própria com GPU compatível e ComfyUI instalado, ouvindo somente em localhost. Instale pesos e dependências do LTX ou Wan conforme respectivas licenças. Exporte workflow em formato API, identifique os nós de texto e imagem, configure geração de pelo menos 8 segundos e nó de saída de vídeo. Exemplo:

```sh
python comfy_worker.py --workflow workflow_api.json --image referencia.png --prompt 'Evaldo abre o livro; vento movimenta as páginas.' --prompt-node 6 --image-node 12 --out output/cena01.mp4
```

IDs ilustrativos, precisam corresponder ao workflow real. Não enviar fotos privadas ao GitHub. O worker usa localhost exclusivamente, não cria serviços pagos. Render continua sendo plano de controle/revisão, não executor GPU. O retorno do worker não comprova proveniência neural: validar modelo, pesos, workflow, job e vídeo por revisão independente. Testes do transporte anterior não substituem testes desta implementação. Ainda não há workflow de modelo homologado nem GPU acessível comprovada.
