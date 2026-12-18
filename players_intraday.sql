-- Tabelas do robô de print do Broadcast (robo_envio_print.v2.ipynb), banco corretoras_peers.
-- Cada ciclo do robô grava 1 linha em raw.players_captura e 6 em raw.players_top3.
--
-- Os valores vêm da leitura de um print: são os da tela, arredondados em duas casas
-- (ex.: 1,93M = 1.930.000), e são ACUMULADOS do pregão até o momento da captura.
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

create table if not exists raw.players_top3 (
    ticker       text        not null,
    capturado_em timestamptz not null,
    lado         text        not null check (lado in ('compra', 'venda')),
    posicao      smallint    not null check (posicao between 1 and 3),
    corretora    text        not null,              -- nome como aparece na tela
    vtt          numeric     not null,              -- volume financeiro acumulado, em R$
    vtt_texto    text        not null,              -- como estava na tela (ex.: 899,10K)
    primary key (ticker, capturado_em, lado, posicao),
    foreign key (ticker, capturado_em)
        references raw.players_captura (ticker, capturado_em) on delete cascade
);

comment on table raw.players_captura is
    'Robô de print do Broadcast: uma linha por captura (cotação, volume total e alertas das conferências).';
comment on table raw.players_top3 is
    'Robô de print do Broadcast: TOP 3 compradores e TOP 3 vendedores de cada captura (Vtt acumulado do pregão).';
