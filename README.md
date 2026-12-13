# Painel de E-commerce

Aplicativo interativo em Dash para analisar os produtos de `ecommerce_estatistica.csv`.

## O que o painel mostra

- **Distribuição de preços:** histograma para localizar as faixas de preço mais comuns.
- **Produtos por estação:** gráfico de rosca para comparar a participação dos grupos de estação.
- **Preço e avaliação:** dispersão em que cada ponto representa um produto; o tamanho indica a quantidade de avaliações em escala logarítmica.
- **Marcas com mais produtos:** barras horizontais com as dez marcas mais frequentes.
- **Produtos por faixa de vendas:** barras com as faixas registradas no CSV.

Os filtros de gênero e estação atualizam os indicadores e todos os gráficos. Rótulos raros ou inconsistentes são agrupados para facilitar a leitura.

## Executar no Windows

1. Abra um terminal nesta pasta.
2. Instale as bibliotecas:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Inicie o aplicativo:

   ```powershell
   python app.py
   ```

4. Abra no navegador o endereço indicado no terminal, normalmente `http://127.0.0.1:8051`.

O CSV precisa ficar na mesma pasta que `app.py`.

## Publicar na internet com Render

1. Acesse o Render e escolha **New > Blueprint**.
2. Conecte o GitHub e selecione `oskrldp/Dasboard_Interativo_EBAC`, branch `main`.
3. O Render lera `render.yaml`, instalar? os pacotes e iniciar? o Dash com Gunicorn.
4. Quando o deploy terminar, abra o endereco `.onrender.com` mostrado no painel do Render. Esse e o link publico para compartilhar.

O `render.yaml` define o comando de instalacao e inicializacao. O `server = app.server` em `app.py` disponibiliza a aplicacao Dash ao servidor Gunicorn.
