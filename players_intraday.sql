-- Tabelas do robô de print do Broadcast (robo_envio_print.v2.ipynb), banco corretoras_peers.
-- Cada ciclo do robô grava 1 linha em raw.players_captura e, em raw.players_corretoras,
-- 1 linha por corretora visível em cada quadro Players (compras e vendas).
--
-- Os valores vêm da leitura de um print: são os da tela, arredondados em duas casas
-- (ex.: 1,93M = 1.930.000), e são ACUMULADOS do pregão até o momento da captura.
-- Só entram as corretoras que cabem no quadro (as de maior Vtt de cada lado); a última
-- linha, quando aparece cortada, fica de fora.
-- O dado oficial e exato do dia continua em raw.negocios_corretora.

create table if not exists raw.players_captura (
    ticker          text        not null references core.dim_fundo (ticker),
    capturado_em    timestamptz not null,           -- momento do print
    data_ref        date        not null,           -- pregão (data local do print)
    atualizado_tela timestamp,                      -- "Atualizado em DD/MM/AAAA às HH:MM" do quadro
    preco           numeric,                        -- último preço da cota
    variacao_pct    numeric,                        -- variação do dia, em %
    vtt_total       numeric,                        -- linha Totais do quadro de compras, em R$
    vtt_total_texto text,                           -- como estava na tela (ex.: 4,32M)
    alertas         text,                           -- conferências que falharam; nulo = tudo certo
    data_carga      timestamptz not null default now(),
    primary key (ticker, capturado_em)
);

create index if not exists players_captura_ticker_data_ref_idx
    on raw.players_captura (ticker, data_ref);

create table if not exists raw.players_corretoras (
    ticker          text        not null,
    capturado_em    timestamptz not null,
    lado            text        not null check (lado in ('compra', 'venda')),
    posicao         smallint    not null check (posicao >= 1),   -- ranking por Vtt dentro do lado
    corretora       text        not null,           -- nome como aparece na tela (pode vir truncado)
    vtt             numeric     not null,           -- volume financeiro acumulado, em R$
    vtt_texto       text        not null,           -- como estava na tela (ex.: 899,10K)
    saldo_vtt       numeric,                        -- coluna Saldo do quadro de vendas (compra − venda), em R$;
    saldo_vtt_texto text,                           --   nulo nas linhas de compra
    med             numeric,                        -- coluna Med: preço médio das compras (ou das vendas) da
                                                    --   corretora, 4 casas; nulo antes de 22/12/2026
    primary key (ticker, capturado_em, lado, posicao),
    foreign key (ticker, capturado_em)
        references raw.players_captura (ticker, capturado_em) on delete cascade
);

-- Recorte com o TOP 3 de cada lado (o que vai na mensagem do WhatsApp).
create or replace view raw.players_top3 as
select ticker, capturado_em, lado, posicao, corretora, vtt, vtt_texto, med
from raw.players_corretoras
where posicao <= 3;

comment on table raw.players_captura is
    'Robô de print do Broadcast: uma linha por captura (cotação, volume total e alertas das conferências).';
comment on table raw.players_corretoras is
    'Robô de print do Broadcast: todas as corretoras visíveis nos quadros de compras e de vendas em cada captura (Vtt acumulado do pregão).';
comment on view raw.players_top3 is
    'TOP 3 compradores e TOP 3 vendedores de cada captura (recorte de raw.players_corretoras).';

-- Histórico: até 18/12/2026 16:42 o robô gravava só o TOP 3, na tabela raw.players_top3.
-- Em 18/12/2026 ela foi renomeada para raw.players_corretoras (com as colunas de saldo) e
-- raw.players_top3 passou a ser a view acima. As capturas anteriores têm só 3 linhas por lado.
-- Em 22/12/2026 entrou a coluna med (em banco já criado:
--   alter table raw.players_corretoras add column if not exists med numeric;
-- e recriar a view acima).
