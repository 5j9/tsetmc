from collections.abc import Iterator as _Iterator, Sequence as _Sequence
from datetime import datetime as _datetime
from typing import Literal as _Literal, TypedDict as _TypedDict
from warnings import deprecated as _deprecated

from html_table_parse import (
    to_dict as _html_to_dict,
    to_list as _html_to_list,
)
from lxml.html import HtmlElement as _HtmlElement, fromstring as _html
from polars import (
    Float64 as _Float64,
    Int64 as _Int64,
    LazyFrame as _LazyFrame,
    Schema as _Schema,
    String as _String,
    col as _col,
    json_normalize as _json_normalize,
)

from tsetmc import (
    Flow as _Flow,
    FlowType as _FlowType,
    _api,
    _get_par_tree,
    _mem_par_tree,
    _numerize,
)


async def boards() -> dict[int, str]:
    """See http://members.tsetmc.com/Loader.aspx?ParTree=121C1913."""
    content = await _mem_par_tree('111C1913')
    table = _html_to_dict(content)
    codes = [int(c) for c in table['کد تابلو']]
    return dict(zip(codes, table['تابلو']))


async def cs_codes() -> dict[str, str]:
    """https://members.tsetmc.com/Loader.aspx?ParTree=111C1213"""
    content = await _mem_par_tree('111C1213')
    table = _html_to_dict(content)
    return dict(zip(table['کد گروه های صنعت'], table['گروه های صنعت']))


async def sectors_summary() -> _LazyFrame:
    j = await _api('MarketData/GetSectorsSummary', fa=True)
    return _LazyFrame(j['sectorSummeries'])


@_deprecated('use sectors_summary instead')
async def industrial_groups_overview() -> _LazyFrame:
    """Return a LazyFrame of industrial groups.

    The result contains info about each group's price change.
    See: http://members.tsetmc.com/Loader.aspx?ParTree=111C1214
    """
    content = await _mem_par_tree('111C1214')
    table = _html_to_list(content)

    return (
        _LazyFrame(table, orient='row')
        .with_columns(
            _col('column_1')
            .str.extract(r'showBar\(([^)]*)\)')
            .alias('showbar_content')
        )
        .with_columns(
            _col('showbar_content')
            .str.split(',')
            .list.get(1)
            .cast(_Int64)
            .alias(':-2'),
            _col('showbar_content')
            .str.split(',')
            .list.get(2)
            .cast(_Int64)
            .alias('-2:0'),
            _col('showbar_content')
            .str.split(',')
            .list.get(3)
            .cast(_Int64)
            .alias('0:2'),
            _col('showbar_content')
            .str.split(',')
            .list.get(4)
            .cast(_Int64)
            .alias('2:'),
        )
        .drop(['column_1', 'showbar_content'])
        .rename({'column_0': 'group'})
    )


async def market_map_data(
    *,
    market: int = 0,
    size: int = 9999,
    sector: int = 0,
    typeSelected: int = 1,
    heven: int = 0,
) -> _LazyFrame:
    j = await _api(
        f'ClosingPrice/GetMarketMap'
        f'?market={market}&size={size}&sector={sector}'
        f'&typeSelected={typeSelected}&hEven={heven}',
        fa=True,
    )
    return _LazyFrame(j)


@_deprecated(
    'major_holders_activity relies on the old tsetmc.com site. No alternative on the new site.'
)
async def major_holders_activity() -> _LazyFrame | None:
    text = await _get_par_tree('15131I')
    html = _html(text)
    trs = html.xpath('//tr')
    if not trs:
        return

    rows = []
    append_row = rows.append

    for tr in trs[1:]:
        tds = tr.xpath('.//td')
        td0 = tds[0]

        inst_div = td0.xpath('.//div[1]')
        if inst_div:
            inst_div = inst_div[0]
            href = inst_div.xpath('.//a[1]/@href')[0]
            ins_code = href[href.rfind('=') + 1 :]
            l30 = inst_div.text_content()
        else:
            ins_code = None
            l30 = None

        holder = td0.xpath('.//li[1]/text()')[0]

        # Get parsed TDs
        parsed_tds = list(_parse_tds(tds))
        row_data = [ins_code, l30, holder, *parsed_tds]
        append_row(row_data)

    # Get column names from header
    header_cols = [th.text for th in trs[0].xpath('.//th')[1:]]
    columns = ('ins_code', 'l30', 'holder', *header_cols)

    # Pad rows to ensure consistent length
    max_cols = len(columns)
    for i, row in enumerate(rows):
        if len(row) < max_cols:
            rows[i] = row + [None] * (max_cols - len(row))
        elif len(row) > max_cols:
            rows[i] = row[:max_cols]

    # Create LazyFrame and forward fill nulls in ins_code and l30
    return _LazyFrame(rows, schema=columns, orient='row').with_columns(
        [
            _col('ins_code').fill_null(strategy='forward'),
            _col('l30').fill_null(strategy='forward'),
        ]
    )


@_deprecated('use get_sector_top instead')
async def top_industry_groups() -> _LazyFrame:
    """http://old.tsetmc.com/Loader.aspx?Partree=15131O"""
    text = await _get_par_tree('15131O')
    table = _html_to_list(text)

    # Skip the header row (first row)
    data_rows = table[1:] if table else []

    return (
        _LazyFrame(data_rows, orient='row')
        .rename(
            {
                'column_0': 'group',
                'column_1': 'mv',
                'column_2': 'tno',
                'column_3': 'tvol',
                'column_4': 'tval',
            }
        )
        .pipe(_numerize, ['mv', 'tno', 'tvol', 'tval'])
    )


SECTOR_TOP_SCHEMA = {
    'lVal30': _String,
    'marketCap': _Float64,
    'qTotCap': _Float64,
    'qTotTran5J': _Float64,
    'zTotTran': _Int64,
}


async def get_sector_top(n: int = 9999) -> _LazyFrame:
    """
    Result columns:
        lVal30: str
        marketCap: float
        zTotTran: int
        qTotTran5J: float
        qTotCap: float
    """
    """tsetmc.com > برترین گروه‌های صنعت > شاخص‌ها"""
    j = await _api(f'MarketData/GetSectorTop/{n}')
    return _LazyFrame(j['sectorTop'], schema=SECTOR_TOP_SCHEMA)


def _parse_tds(tds: _Sequence[_HtmlElement]) -> _Iterator[float | None]:
    for td in tds[1:]:
        text = td.text
        try:
            yield float(text.replace(',', ''))
        except ValueError:
            if td == '\xa0':
                yield None


class MarketOverview(_TypedDict):
    indexChange: float
    indexEqualWeightedChange: float
    indexEqualWeightedLastValue: float
    indexLastValue: float
    lastDataDEven: int
    lastDataHEven: int
    marketActivityDEven: int
    marketActivityHEven: int
    marketActivityQTotCap: float
    marketActivityQTotTran: float
    marketActivityTimestamp: _datetime
    marketActivityZTotTran: int
    marketState: str
    marketStateTitle: str
    marketValue: float
    marketValueBase: float


async def market_overview(*, flow: _FlowType = _Flow.BOURSE) -> MarketOverview:
    """tsetmc.com > در یک نگاه"""
    j = await _api(f'MarketData/GetMarketOverview/{flow}')
    overview = j['marketOverview']
    overview['marketActivityTimestamp'] = _datetime.strptime(
        f'{overview["marketActivityDEven"]}{overview["marketActivityHEven"]:>06}',
        '%Y%m%d%H%M%S',
    )
    return overview


async def related_companies(cs: str) -> dict[str, _LazyFrame]:
    j = await _api(f'ClosingPrice/GetRelatedCompany/{cs}')

    data = j['relatedCompany']
    df = _LazyFrame(data)

    # Handle the instrument struct specifically (similar to trade_top)
    if data and isinstance(data[0], dict) and 'instrument' in data[0]:
        # Drop top-level insCode if it exists (instrument has it)
        df = df.drop('insCode', strict=False)
        df = df.unnest('instrument')

    # Convert relatedCompanyThirtyDayHistory (no nested structs)
    related_history = _LazyFrame(j['relatedCompanyThirtyDayHistory'])

    return {
        'relatedCompany': df,
        'relatedCompanyThirtyDayHistory': related_history,
    }


async def messages(
    *, flow: _FlowType = _Flow.GENERAL, top: int | str = 200
) -> _LazyFrame:
    """See also: ``search_messages`` and ``Instrument.messages``."""
    j = await _api(f'Msg/GetMsgByFlow/{flow}/{top}', fa=True)
    return _LazyFrame(j['msg'])


async def instrument_states(*, top: int = 200) -> _LazyFrame:
    """See also: ``Instrument.states``."""
    j = await _api(f'MarketData/GetInstrumentStateTop/{top}')
    return _LazyFrame(j['instrumentState'])


async def search_messages(*, sh_date: str, term: str) -> _LazyFrame:
    """https://tsetmc.com/MsgTop

    :param term: Only return messages containing this term.
    :param sh_date: Solar Hijri date string in 'YYYY-mm-dd' format.

    See also: ``messages`` and ``Instrument.messages``.
    """
    j = await _api(f'Msg/GetMsgByDevenAndLVal18AFC/{sh_date}/{term}', fa=True)
    return _LazyFrame(j['msg'])


async def trade_top(
    *,
    category: _Literal[
        'CommodityFund',
        'ETF',
        'MostTradedETF',
        'MostVisited',
        'PClosingBtmETF',
        'PClosingTopETF',
    ],
    flow: _FlowType = _Flow.BOURSE,
    top: int | str = '9999',
) -> _LazyFrame:
    j = await _api(
        f'ClosingPrice/GetTradeTop/{category}/{flow}/{top}', fa=True
    )

    data = j['tradeTop']
    df = _LazyFrame(data)

    # Check if the data has the 'instrument' field by looking at the first item
    if data and isinstance(data[0], dict) and 'instrument' in data[0]:
        # Drop top-level insCode if it exists (instrument has it, avoid duplication)
        df = df.drop('insCode', strict=False)
        df = df.unnest('instrument')

    return df


PREPARED_DATA_SCHEMA = {
    'id': _Int64,
    'symbol': _String,
    'name': _String,
    'title': _String,
    'sentDateTime_Gregorian': _String,
    'publishDateTime_Gregorian': _String,
    'publishDateTime_DEven': _Int64,
    'mainTableRowID': _Int64,
    'hasHtmlReport': _Int64,
    'hasExcelReport': _Int64,
    'hasPDFReport': _Int64,
    'hasXMLReport': _Int64,
    'attachmentID': _Int64,
    'contentType': _Int64,
    'fileName': _String,
    'fileExtension': _String,
    'tracingNo': _String,
}


async def prepared_data(*, top: int = 200) -> _LazyFrame:
    """Get the latest prepared Codal data."""
    j = await _api(f'Codal/GetPreparedData/{top}')
    return _LazyFrame(j['preparedData'], schema=PREPARED_DATA_SCHEMA)


PRICE_ADJUST_SCHEMA = _Schema(
    {
        'insCode': _Int64,
        'dEven': _Int64,
        'pClosing': _Float64,
        'pClosingNotAdjusted': _Float64,
        'corporateTypeCode': _Int64,
        'instrument.cValMne': _String,
        'instrument.lVal18': _String,
        'instrument.cSocCSAC': _String,
        'instrument.lSoc30': _String,
        'instrument.yMarNSC': _String,
        'instrument.yVal': _String,
        'instrument.insCode': _String,
        'instrument.lVal30': _String,
        'instrument.lVal18AFC': _String,
        'instrument.flow': _Int64,
        'instrument.cIsin': _String,
        'instrument.zTitad': _Float64,
        'instrument.baseVol': _Int64,
        'instrument.instrumentID': _String,
        'instrument.cgrValCot': _String,
        'instrument.cComVal': _String,
        'instrument.lastDate': _Int64,
        'instrument.sourceID': _Int64,
        'instrument.flowTitle': _String,
        'instrument.cgrValCotTitle': _String,
    }
)


async def price_adjust_by_flow(*, flow: int = 1, top: int = 999) -> _LazyFrame:
    """Get price adjustment data by market flow."""
    j = await _api(f'ClosingPrice/GetPriceAdjustByFlow/{flow}/{top}')
    return _json_normalize(
        j['priceAdjust'],
        schema=PRICE_ADJUST_SCHEMA,
    ).lazy()
