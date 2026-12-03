from polars import Float64, Int64, String
from pytest import warns
from pytest_aiohutils import file, validate_dict

from tsetmc import Flow
from tsetmc.general import (
    PREPARED_DATA_SCHEMA,
    PRICE_ADJUST_SCHEMA,
    SECTOR_TOP_SCHEMA,
    MarketOverview,
    boards,
    cs_codes,
    get_sector_top,
    industrial_groups_overview,  # ty: ignore[deprecated]
    instrument_states,
    major_holders_activity,  # ty: ignore[deprecated]
    market_map_data,
    market_overview,
    messages,
    prepared_data,
    price_adjust_by_flow,
    search_messages,
    sectors_summary,
    top_industry_groups,  # ty: ignore[deprecated]
)


@file('boards.html')
async def test_boards() -> None:
    assert await boards() == {
        1: 'تابلو اصلی',
        3: 'تابلو فرعی',
        4: 'تابلو غیر رسمی',
        5: 'فهرست اولیه',
        6: 'تابلو شاخص',
        7: 'فهرست مشروط',
        8: 'ابزار مشتقه',
        9: 'بازار اوراق بدهی',
    }


@file('cs_codes.html')
async def test_cs_codes() -> None:
    assert await cs_codes() == {
        '01': 'زراعت و خدمات وابسته',
        '02': 'جنگلداری و ماهیگیری',
        '10': 'استخراج زغال سنگ',
        '11': 'استخراج نفت گاز و خدمات جنبی جز اکتشاف',
        '13': 'استخراج کانه های فلزی',
        '14': 'استخراج سایر معادن',
        '15': 'حذف شده- فرآورده\u200cهای غذایی و آشامیدنی',
        '17': 'منسوجات',
        '19': 'دباغی، پرداخت چرم و ساخت انواع پاپوش',
        '20': 'محصولات چوبی',
        '21': 'محصولات کاغذی',
        '22': 'انتشار، چاپ و تکثیر',
        '23': 'فراورده های نفتی، کک و سوخت هسته ای',
        '24': 'حذف شده-مواد و محصولات شیمیایی',
        '25': 'لاستیک و پلاستیک',
        '26': 'تولید محصولات کامپیوتری الکترونیکی ونوری',
        '27': 'فلزات اساسی',
        '28': 'ساخت محصولات فلزی',
        '29': 'ماشین آلات و تجهیزات',
        '31': 'ماشین آلات و دستگاه\u200cهای برقی',
        '32': 'ساخت دستگاه\u200cها و وسایل ارتباطی',
        '33': 'ابزارپزشکی، اپتیکی و اندازه\u200cگیری',
        '34': 'خودرو و ساخت قطعات',
        '35': 'سایر تجهیزات حمل و نقل',
        '36': 'مبلمان و مصنوعات دیگر',
        '38': 'قند و شکر',
        '39': 'شرکتهای چند رشته ای صنعتی',
        '40': 'عرضه برق، گاز، بخاروآب گرم',
        '41': 'جمع آوری، تصفیه و توزیع آب',
        '42': 'محصولات غذایی و آشامیدنی به جز قند و شکر',
        '43': 'مواد و محصولات دارویی',
        '44': 'محصولات شیمیایی',
        '45': 'پیمانکاری صنعتی',
        '46': 'تجارت عمده فروشی به جز وسایل نقلیه موتور',
        '47': 'خرده فروشی،باستثنای وسایل نقلیه موتوری',
        '49': 'کاشی و سرامیک',
        '50': 'تجارت عمده وخرده فروشی وسائط نقلیه موتور',
        '51': 'حمل و نقل هوایی',
        '52': 'انبارداری و حمایت از فعالیتهای حمل و نقل',
        '53': 'سیمان، آهک و گچ',
        '54': 'سایر محصولات کانی غیرفلزی',
        '55': 'هتل و رستوران',
        '56': 'سرمایه گذاریها',
        '57': 'بانکها و موسسات اعتباری',
        '58': 'سایر واسطه گریهای مالی',
        '59': 'اوراق حق تقدم استفاده از تسهیلات مسکن',
        '60': 'حمل ونقل، انبارداری و ارتباطات',
        '61': 'حمل و نقل آبی',
        '63': 'فعالیت های پشتیبانی و کمکی حمل و نقل',
        '64': 'مخابرات',
        '65': 'واسطه\u200cگری\u200cهای مالی و پولی',
        '66': 'بیمه وصندوق بازنشستگی به جزتامین اجتماعی',
        '67': 'فعالیتهای کمکی به نهادهای مالی واسط',
        '68': 'صندوق سرمایه گذاری قابل معامله',
        '69': 'اوراق تامین مالی',
        '70': 'انبوه سازی، املاک و مستغلات',
        '71': 'فعالیت مهندسی، تجزیه، تحلیل و آزمایش فنی',
        '72': 'رایانه و فعالیت\u200cهای وابسته به آن',
        '73': 'اطلاعات و ارتباطات',
        '74': 'خدمات فنی و مهندسی',
        '76': 'اوراق بهادار مبتنی بر دارایی فکری',
        '77': 'فعالبت های اجاره و لیزینگ',
        '80': 'تبلیغات و بازار پژوهی',
        '82': 'فعالیت پشتیبانی اجرائی اداری وحمایت کسب',
        '84': 'سلامت انسان و مددکاری اجتماعی',
        '90': 'فعالیت های هنری، سرگرمی و خلاقانه',
        '93': 'فعالیتهای فرهنگی و ورزشی',
        '98': 'گروه اوراق غیرفعال',
        'X1': 'شاخص',
    }


@file('sectors_summary.json')
async def test_sectors_summary() -> None:
    lf = await sectors_summary()
    df = lf.collect()

    # Check full schema
    expected_schema = {
        'cSecVal': String,
        'lSecVal': String,
        'c1': Int64,
        'c2': Int64,
        'c3': Int64,
        'c4': Int64,
    }

    assert dict(df.schema) == expected_schema
    assert df.height >= 10


@file('industrial_groups_overview.html')
async def test_industrial_groups_overview() -> None:
    with warns(DeprecationWarning):
        lf = await industrial_groups_overview()  # ty: ignore[deprecated]

    df = lf.collect()

    # Check both column names and dtypes
    expected = {
        'group': String,
        ':-2': Int64,
        '-2:0': Int64,
        '0:2': Int64,
        '2:': Int64,
    }

    assert dict(df.schema) == expected
    assert len(df) >= 10


@file('weatherforecast.json')
async def test_market_map_data() -> None:
    lf = await market_map_data()
    df = lf.collect()

    if df.height == 0:
        return

    assert df.height > 300
    assert not df['lVal18AFC'].str.contains('ي').any()

    # Check schema
    expected_schema = {
        'insCode': String,
        'dEven': Int64,
        'hEven': Int64,
        'pClosing': Float64,
        'pDrCotVal': Float64,
        'zTotTran': Float64,
        'qTotTran5J': Float64,
        'qTotCap': Float64,
        'priceYesterday': Float64,
        'lVal18AFC': String,
        'lVal30': String,
        'lSecVal': String,
        'marketCap': Float64,
        'percent': Float64,
        'priceChangePercent': Float64,
        'hEvenShow': String,
        'color': String,
        'fontSize': Int64,
        'fontColor': String,
        'customLabel': String,
    }

    assert dict(df.schema) == expected_schema


@file('major_holders_activity.html')
async def test_major_holders_activity() -> None:
    with warns(DeprecationWarning):
        lf = await major_holders_activity()  # ty: ignore[deprecated]
    if lf is None:
        return
    df = lf.collect()

    # Build expected schema dynamically
    # First 3 columns are strings, rest are float64
    expected_schema: dict = {
        'ins_code': String,
        'l30': String,
        'holder': String,
    }

    # Remaining columns have dates as names and should be float64
    for col in df.columns[3:]:
        expected_schema[col] = Float64

    assert dict(df.schema) == expected_schema


@file('top_industry_groups.html')
async def test_top_industry_groups() -> None:
    with warns(DeprecationWarning):
        lf = await top_industry_groups()  # ty: ignore[deprecated]
    df = lf.collect()

    # Check if DataFrame is empty
    if df.height == 0:
        return

    # Check full schema
    expected_schema = {
        'group': String,
        'mv': Float64,
        'tno': Float64,
        'tvol': Float64,
        'tval': Float64,
    }

    # Check each column's dtype
    for col, expected_dtype in expected_schema.items():
        assert col in df.columns
        assert df[col].dtype == expected_dtype, (
            f'Column {col} has dtype {df[col].dtype}, expected {expected_dtype}'
        )


@file('market_overview.json')
async def test_market_overview() -> None:
    d = await market_overview()
    validate_dict(d, MarketOverview)


MSG_SCHEMA = {
    'tseMsgIdn': Int64,
    'dEven': Int64,
    'hEven': Int64,
    'tseTitle': String,
    'tseDesc': String,
    'flow': Int64,
}


@file('messages.json')
async def test_messages() -> None:
    lf = await messages(top=3, flow=Flow.ENERGY)
    df = lf.collect()

    # Check length
    assert df.height == 3

    # Check schema
    assert dict(df.schema) == MSG_SCHEMA

    # Check that all titles contain 'بورس انرژی'
    assert df['tseTitle'].str.contains('بورس انرژی', literal=True).all()


INSTRUMENT_STATE_SCHEMA = {
    'idn': Int64,
    'dEven': Int64,
    'hEven': Int64,
    'insCode': String,
    'lVal18AFC': String,
    'lVal30': String,
    'cEtaval': String,
    'realHeven': Int64,
    'underSupervision': Int64,
    'cEtavalTitle': String,
}


@file('instrument_states.json')
async def test_instrument_states() -> None:
    lf = await instrument_states(top=3)
    df = lf.collect()

    # Check length
    assert df.height == 3

    # Check schema
    assert dict(df.schema) == INSTRUMENT_STATE_SCHEMA

    # Check that all instrument codes are non-empty
    assert df['insCode'].is_not_null().all()
    assert (df['insCode'] != '').all()


@file('search_messages.json')
async def test_search_messages() -> None:
    term = 'صندوق'
    lf = await search_messages(sh_date='1400-11-02', term=term)
    df = lf.collect()

    # Check that all messages contain the search term
    assert df['tseDesc'].str.contains(term, literal=True).all()
    assert dict(df.schema) == MSG_SCHEMA


@file('prepared_data.json')
async def test_prepared_data() -> None:
    lf = await prepared_data(top=3)
    df = lf.collect()

    # Check length
    assert df.height == 3

    # Check schema
    assert dict(df.schema) == PREPARED_DATA_SCHEMA

    # Check that all IDs are non-null
    assert df['id'].is_not_null().all()

    # Check that all titles are non-empty
    assert (df['title'].str.len_chars() > 0).all()


@file('get_sector_top.json')
async def test_get_sector_top() -> None:
    lf = await get_sector_top()
    df = lf.collect()
    assert dict(df.schema) == SECTOR_TOP_SCHEMA


@file('get_price_adjust_by_flow.json')
async def test_get_price_adjust_by_flow() -> None:
    lf = await price_adjust_by_flow()
    df = lf.collect()
    assert dict(df.schema) == PRICE_ADJUST_SCHEMA
