"""
Initial catalog for TradeApps Hub.
All seeded entries start with verification_status='pending' until an admin performs
and confirms live source & fee verification.
"""

CATEGORIES_SEED = [{'category_name': 'Stock Market Trading',
  'slug': 'stock-market-trading',
  'category_description': 'Discount and full-service stock brokers, equity delivery, intraday, IPO, and '
                          'mutual fund trading platforms.',
  'category_icon': 'fa-solid fa-arrow-trend-up'},
 {'category_name': 'Forex Trading',
  'slug': 'forex-trading',
  'category_description': 'Global currency and multi-asset trading terminals with institutional charting and '
                          'order execution.',
  'category_icon': 'fa-solid fa-globe'},
 {'category_name': 'Cryptocurrency Trading',
  'slug': 'cryptocurrency-trading',
  'category_description': 'Spot, derivatives, and portfolio platforms for buying, selling, and managing '
                          'digital assets.',
  'category_icon': 'fa-brands fa-bitcoin'},
 {'category_name': 'Options Trading',
  'slug': 'options-trading',
  'category_description': 'Specialized derivatives platforms for option chains, strategy builders, payoff '
                          'graphs, and OI analytics.',
  'category_icon': 'fa-solid fa-layer-group'},
 {'category_name': 'Trading Analysis Tools',
  'slug': 'trading-analysis-tools',
  'category_description': 'Technical charting, fundamental stock screeners, market scanners, and global '
                          'financial news tools.',
  'category_icon': 'fa-solid fa-magnifying-glass-chart'},
 {'category_name': 'Algorithmic Trading',
  'slug': 'algorithmic-trading',
  'category_description': 'No-code and programmatic platforms for strategy coding, backtesting, and '
                          'automated trade execution.',
  'category_icon': 'fa-solid fa-terminal'},
 {'category_name': 'Desktop Trading Software',
  'slug': 'desktop-trading-software',
  'category_description': 'Native high-performance desktop terminals engineered for multi-monitor setups and '
                          'fast execution.',
  'category_icon': 'fa-solid fa-desktop'},
 {'category_name': 'Trading Journals and Backtesting',
  'slug': 'trading-journals-and-backtesting',
  'category_description': 'Automated trade journaling, performance analytics, and historical strategy replay '
                          'platforms.',
  'category_icon': 'fa-solid fa-book-open'},
 {'category_name': 'Trading Learning & Books',
  'slug': 'trading-learning-and-books',
  'category_description': 'Free official trading books, structured market courses, regulatory investor '
                          'documents, and educational guides.',
  'category_icon': 'fa-solid fa-graduation-cap'}]

APPLICATIONS_SEED = [{'app_name': 'Zerodha Kite',
  'publisher': 'Zerodha Broking Ltd.',
  'pricing_model': 'Discount Broker',
  'region': 'India',
  'category_slug': 'stock-market-trading',
  'extra_categories': [],
  'description': 'Fast, clean web and mobile trading platform by Zerodha for equities, F&O, currencies, and '
                 'commodities.',
  'detailed_description': "Kite is Zerodha's flagship trading platform featuring TradingView and ChartIQ "
                          'charting, lightning-fast order execution, GTT (Good Till Triggered) orders, '
                          'basket orders, and seamless integration with Console and Coin.',
  'features': 'Dual charting engines (TradingView & ChartIQ)\n'
              'Good Till Triggered (GTT) & Basket orders\n'
              '100+ technical indicators and drawing tools\n'
              'Real-time market depth (20-level)\n'
              'UPI & instant fund transfers',
  'important_notice': 'Requires an active Zerodha Demat and trading account. Securities investments are '
                      'subject to market risks.',
  'logo': 'zerodha-kite.svg',
  'official_website': 'https://zerodha.com',
  'featured': True,
  'verification_status': 'pending',
  'popularity_score': 98,
  'downloads': {'Web': 'https://kite.zerodha.com',
                'Android': 'https://play.google.com/store/apps/details?id=com.zerodha.kite3'},
  'is_broker': True,
  'api_available': True,
  'api_docs_url': 'https://kite.trade/',
  'algo_support': True,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'India (NSE, BSE, MCX)',
  'trading_segments': 'Equity, F&O, Currency, Commodity, IPO, Mutual Funds',
  'charting_features': 'TradingView & ChartIQ multi-charting',
  'technical_indicators': '100+ built-in indicators',
  'advantages': 'Clean low-clutter interface\n'
                'Dual TradingView and ChartIQ charting\n'
                'Kite Connect REST/WebSocket APIs for algo developers',
  'limitations': 'Kite Connect API carries a separate monthly fee\nFocused strictly on Indian markets',
  'customer_support': 'Official support portal & ticket system',
  'official_source_url': 'https://zerodha.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Groww',
  'publisher': 'Nextbillion Technology Pvt. Ltd.',
  'pricing_model': 'Discount Broker',
  'region': 'India',
  'category_slug': 'stock-market-trading',
  'extra_categories': [],
  'description': 'Beginner-friendly investing and trading platform for stocks, ETFs, IPOs, F&O, and direct '
                 'mutual funds.',
  'detailed_description': 'Groww combines a clutter-free user interface with fast stock order placement, '
                          'direct mutual fund tracking, IPO applications via UPI, and integrated technical '
                          'charts for active traders.',
  'features': 'Stocks, ETFs, IPOs & Direct Mutual Funds\n'
              'Clean F&O option chain and intraday charts\n'
              'One-click UPI IPO applications\n'
              'Paperless Demat onboarding\n'
              'Portfolio analytics and P&L reports',
  'important_notice': 'Verify brokerage charges and SEBI registration details on the official Groww website '
                      'before opening an account.',
  'logo': 'groww.svg',
  'official_website': 'https://groww.in',
  'featured': True,
  'verification_status': 'pending',
  'popularity_score': 95,
  'downloads': {'Web': 'https://groww.in',
                'Android': 'https://play.google.com/store/apps/details?id=com.nextbillion.groww'},
  'is_broker': True,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': False,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'India (NSE, BSE)',
  'trading_segments': 'Equity, F&O, IPO, Direct Mutual Funds, ETFs',
  'charting_features': 'Built-in web & mobile candlestick charts',
  'technical_indicators': 'Standard intraday indicators',
  'advantages': 'Very approachable UI for first-time equity and MF investors\n'
                'Simple UPI-based IPO applications\n'
                'Unified stocks and direct mutual funds dashboard',
  'limitations': 'Less suited for multi-monitor desktop scalping\nNo public retail trading API',
  'customer_support': 'In-app help center & email support',
  'official_source_url': 'https://groww.in',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Angel One',
  'publisher': 'Angel One Ltd.',
  'pricing_model': 'Discount Broker',
  'region': 'India',
  'category_slug': 'stock-market-trading',
  'extra_categories': [],
  'description': 'Full-featured stock trading super-app offering equities, derivatives, mutual funds, and '
                 'SmartAPI.',
  'detailed_description': 'Angel One provides retail investors and active traders with advanced charting, '
                          'SmartAPI for algo integration, advisory insights, and multi-segment trading '
                          'across NSE, BSE, and MCX.',
  'features': 'Equity, F&O, Commodity & Currency trading\n'
              'TradingView-powered interactive charts\n'
              'SmartAPI support for automated strategies\n'
              'Margin Trading Facility (MTF)\n'
              'Pre-built advisory baskets',
  'important_notice': "Official app downloads are available via Angel One's official portal and verified app "
                      'stores.',
  'logo': 'angel-one.svg',
  'official_website': 'https://www.angelone.in',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 88,
  'downloads': {'Web': 'https://www.angelone.in'},
  'is_broker': True,
  'api_available': True,
  'api_docs_url': None,
  'algo_support': True,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'India (NSE, BSE, MCX, NCDEX)',
  'trading_segments': 'Equity, F&O, Commodity, Currency, Mutual Funds, IPO',
  'charting_features': 'TradingView-powered web and mobile charts',
  'technical_indicators': '100+ technical indicators',
  'advantages': 'SmartAPI available for automated order placement\n'
                'Broad multi-segment coverage\n'
                'Built-in research and thematic baskets',
  'limitations': 'Interface includes advisory prompts that active traders may want to disable\n'
                 'Verify current tariff terms on angelone.in',
  'customer_support': 'Phone & support portal',
  'official_source_url': 'https://www.angelone.in',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Upstox',
  'publisher': 'RKSV Securities India Pvt. Ltd.',
  'pricing_model': 'Discount Broker',
  'region': 'India',
  'category_slug': 'stock-market-trading',
  'extra_categories': [],
  'description': 'High-speed trading terminal with dedicated pro mode, option chain analytics, and '
                 'TradingView charts.',
  'detailed_description': 'Upstox Pro delivers dual modes for investors and active traders, featuring '
                          'instant order execution, strategy builders, GTT orders, and multi-chart layouts.',
  'features': 'Upstox Pro Web & Mobile experience\n'
              'Built-in Option Strategy Builder\n'
              'Ready-made smart lists and screeners\n'
              'GTT orders & trailing stop-loss\n'
              'Mutual funds, IPOs & Gold investments',
  'important_notice': 'Use only official upstox.com and pro.upstox.com domains when logging in.',
  'logo': 'upstox.svg',
  'official_website': 'https://upstox.com',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 86,
  'downloads': {'Web': 'https://pro.upstox.com',
                'Android': 'https://play.google.com/store/apps/details?id=in.upstox.app'},
  'is_broker': True,
  'api_available': True,
  'api_docs_url': 'https://upstox.com/developer/api-documentation/',
  'algo_support': True,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'India (NSE, BSE, MCX)',
  'trading_segments': 'Equity, F&O, Commodity, Currency, Mutual Funds, IPO',
  'charting_features': 'TradingView Pro charting workspaces',
  'technical_indicators': '100+ indicators & drawing tools',
  'advantages': 'Dedicated Upstox Pro mode for active traders\n'
                'Official Upstox Developer API documentation\n'
                'Built-in option strategy builder',
  'limitations': 'Focused on Indian exchanges only\nConfirm latest AMC/brokerage schedule on upstox.com',
  'customer_support': 'In-app chat & ticket support',
  'official_source_url': 'https://upstox.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Dhan',
  'publisher': 'Raise Financial Services',
  'pricing_model': 'Discount Broker',
  'region': 'India',
  'category_slug': 'stock-market-trading',
  'extra_categories': [],
  'description': 'Trader-focused platform built for ultra-fast execution, TradingView direct integration, '
                 'and options trading.',
  'detailed_description': 'Dhan offers dedicated apps including Options Trader and tv.dhan.co, giving '
                          'scalpers and derivatives traders direct chart-based trading, webhook alerts, and '
                          'instant pledge margins.',
  'features': 'Direct TradingView chart trading (tv.dhan.co)\n'
              'Dedicated Options Trader tools & payoff graphs\n'
              'Webhook alerts to orders\n'
              'Instant margin against shares\n'
              'Fast multi-leg basket execution',
  'important_notice': 'Check official dhan.co links for mobile and web trading terminal access.',
  'logo': 'dhan.svg',
  'official_website': 'https://dhan.co',
  'featured': True,
  'verification_status': 'pending',
  'popularity_score': 87,
  'downloads': {'Web': 'https://dhan.co'},
  'is_broker': True,
  'api_available': True,
  'api_docs_url': 'https://dhanhq.co/',
  'algo_support': True,
  'beginner_friendly': False,
  'open_source': False,
  'supported_markets': 'India (NSE, BSE, MCX)',
  'trading_segments': 'Equity, F&O, Commodity, Currency, ETFs',
  'charting_features': 'Direct TradingView chart trading (tv.dhan.co)',
  'technical_indicators': 'Full TradingView indicator suite',
  'advantages': 'Direct chart-to-order TradingView execution\n'
                'Webhook alerts and DhanHQ APIs\n'
                'Dedicated Options Trader interface',
  'limitations': 'Feature density may feel overwhelming for passive long-term investors\nIndian markets only',
  'customer_support': 'Dedicated trader support & community forum',
  'official_source_url': 'https://dhan.co',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'FYERS',
  'publisher': 'FYERS Securities Pvt. Ltd.',
  'pricing_model': 'Discount Broker',
  'region': 'India',
  'category_slug': 'stock-market-trading',
  'extra_categories': [],
  'description': 'Chart-centric Indian stock broker offering advanced TradingView terminals and free trading '
                 'APIs.',
  'detailed_description': 'FYERS focuses heavily on technical traders with seamless TradingView integration, '
                          '24+ years of historical EOD data, multi-chart workspaces, and developer-friendly '
                          'APIs.',
  'features': 'Trade directly from TradingView charts\n'
              'Free developer API for algo trading\n'
              'Integrated Option Chain & OI analysis\n'
              'Symbol comparison & multi-screen layouts\n'
              'Zero brokerage on equity delivery',
  'important_notice': 'Review FYERS official pricing and margin policies on fyers.in.',
  'logo': 'fyers.svg',
  'official_website': 'https://fyers.in',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 80,
  'downloads': {'Web': 'https://fyers.in'},
  'is_broker': True,
  'api_available': True,
  'api_docs_url': 'https://myapi.fyers.in/',
  'algo_support': True,
  'beginner_friendly': False,
  'open_source': False,
  'supported_markets': 'India (NSE, BSE, MCX)',
  'trading_segments': 'Equity, F&O, Commodity, Currency, IPO',
  'charting_features': 'TradingView charts with 24+ years EOD history',
  'technical_indicators': '100+ indicators & custom layouts',
  'advantages': 'Deep TradingView integration across web and desktop browser\n'
                'Developer-friendly FYERS API\n'
                'Long historical EOD chart data',
  'limitations': 'Oriented primarily toward technical and active traders\nIndian exchanges only',
  'customer_support': 'Support portal, email & phone',
  'official_source_url': 'https://fyers.in',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': '5paisa',
  'publisher': '5paisa Capital Ltd.',
  'pricing_model': 'Discount Broker',
  'region': 'India',
  'category_slug': 'stock-market-trading',
  'extra_categories': [],
  'description': 'Discount stock broker featuring flat-fee pricing, FnO 360 tools, and multi-asset trading.',
  'detailed_description': '5paisa offers flat per-order brokerage across equity, derivatives, currency, and '
                          'commodity segments alongside research screeners and wealth trackers.',
  'features': 'Flat per-order discount brokerage\n'
              'FnO 360 derivatives suite\n'
              'Automated Stock SIPs\n'
              'Instant MTF leverage\n'
              'Research & portfolio health score',
  'important_notice': 'Verify tariff plans and official app store publisher details via 5paisa.com.',
  'logo': '5paisa.svg',
  'official_website': 'https://www.5paisa.com',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 76,
  'downloads': {'Web': 'https://www.5paisa.com'},
  'is_broker': True,
  'api_available': True,
  'api_docs_url': None,
  'algo_support': True,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'India (NSE, BSE, MCX)',
  'trading_segments': 'Equity, F&O, Commodity, Currency, Mutual Funds',
  'charting_features': 'Web & mobile charts with FnO 360 tools',
  'technical_indicators': 'Standard technical indicators',
  'advantages': 'FnO 360 derivatives toolkit\nStock SIP automation\nDeveloper APIs for custom integrations',
  'limitations': 'Tiered subscription packs vary by plan\nVerify AMC terms on 5paisa.com',
  'customer_support': 'Ticket & phone support',
  'official_source_url': 'https://www.5paisa.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'ICICI Direct',
  'publisher': 'ICICI Securities Ltd.',
  'pricing_model': 'Full-Service Broker',
  'region': 'India',
  'category_slug': 'stock-market-trading',
  'extra_categories': [],
  'description': 'Bank-backed full-service broking and wealth management platform by ICICI Securities.',
  'detailed_description': 'ICICI Direct provides 3-in-1 banking, Demat, and trading integration alongside '
                          'institutional equity research, Neo brokerage plans, and global investing access.',
  'features': '3-in-1 Bank, Demat & Trading integration\n'
              'Institutional research & stock ideas\n'
              'Equity, F&O, Mutual Funds, Bonds & NPS\n'
              'Margin Trading & eATM instant payout\n'
              'Dedicated Prime & Neo plans',
  'important_notice': 'Requires an ICICI Direct trading account. Confirm brokerage plan terms on '
                      'icicidirect.com.',
  'logo': 'icici-direct.svg',
  'official_website': 'https://www.icicidirect.com',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 78,
  'downloads': {'Web': 'https://www.icicidirect.com',
                'Android': 'https://play.google.com/store/apps/details?id=com.icicidirect.idirectsuper'},
  'is_broker': True,
  'api_available': True,
  'api_docs_url': None,
  'algo_support': True,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'India (NSE, BSE) & Global via partners',
  'trading_segments': 'Equity, F&O, Mutual Funds, Bonds, NPS, IPO',
  'charting_features': 'Web charts & Breeze API integrations',
  'technical_indicators': 'Standard technical overlays',
  'advantages': '3-in-1 ICICI Bank + Demat + Trading integration\n'
                'Extensive institutional research reports\n'
                'Wide range of wealth products beyond equities',
  'limitations': 'Standard brokerage plans can be higher than discount brokers unless on Prime/Neo\n'
                 'Heavier legacy web workflows',
  'customer_support': 'Branch, phone & online portal',
  'official_source_url': 'https://www.icicidirect.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Kotak Neo',
  'publisher': 'Kotak Securities Ltd.',
  'pricing_model': 'Discount Broker',
  'region': 'India',
  'category_slug': 'stock-market-trading',
  'extra_categories': [],
  'description': 'Modern trading platform by Kotak Securities with Trade Free plans and fast order routing.',
  'detailed_description': 'Kotak Neo is built on a cloud-native architecture offering fast market feeds, '
                          'basket orders, Payoff Analyzer, and Trade Free pricing options for young and '
                          'active traders.',
  'features': 'Trade Free & Trade Free Youth pricing\n'
              'Integrated Option Chain & Payoff Analyzer\n'
              'TradingView charts & market depth\n'
              'Mutual funds & IPO applications\n'
              'Backed by Kotak Securities',
  'important_notice': 'Check Kotak Neo eligibility and plan charges at kotakneo.com.',
  'logo': 'kotak-neo.svg',
  'official_website': 'https://www.kotakneo.com',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 81,
  'downloads': {'Web': 'https://www.kotakneo.com',
                'Android': 'https://play.google.com/store/apps/details?id=com.kotak.neo',
                'iOS': 'https://apps.apple.com/in/app/kotak-neo-stock-market-trading/id1553056779'},
  'is_broker': True,
  'api_available': True,
  'api_docs_url': None,
  'algo_support': True,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'India (NSE, BSE, MCX)',
  'trading_segments': 'Equity, F&O, Commodity, Currency, Mutual Funds, IPO',
  'charting_features': 'TradingView charts & Payoff Analyzer',
  'technical_indicators': '100+ indicators',
  'advantages': 'Bank-backed broker with modern cloud terminal\n'
                'Built-in Payoff Analyzer for options\n'
                'Official Neo Trade API',
  'limitations': 'Plan eligibility differs between Trade Free and Youth tiers\nIndian exchanges only',
  'customer_support': 'Phone & digital support desk',
  'official_source_url': 'https://www.kotakneo.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'HDFC Sky',
  'publisher': 'HDFC Securities Ltd.',
  'pricing_model': 'Discount Broker',
  'region': 'India',
  'category_slug': 'stock-market-trading',
  'extra_categories': [],
  'description': 'All-in-one discount broking app by HDFC Securities for Indian stocks, F&O, IPOs, and '
                 'global equities.',
  'detailed_description': "HDFC Sky combines HDFC Securities' research heritage with modern discount "
                          'pricing, allowing traders to access Indian equities, derivatives, ETFs, and US '
                          'stocks from one dashboard.',
  'features': 'Flat brokerage across equity & F&O\n'
              'HDFC Securities research recommendations\n'
              'Global / US stock investing access\n'
              'Curated stock baskets & Margin Trading\n'
              'Zero AMC promotional first-year plans',
  'important_notice': 'Visit hdfcsky.com directly for verified app store links and account terms.',
  'logo': 'hdfc-sky.svg',
  'official_website': 'https://www.hdfcsky.com',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 77,
  'downloads': {'Web': 'https://www.hdfcsky.com'},
  'is_broker': True,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': False,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'India (NSE, BSE, MCX) & US Stocks',
  'trading_segments': 'Equity, F&O, Mutual Funds, ETFs, US Equities, IPO',
  'charting_features': 'TradingView charts on web & app',
  'technical_indicators': 'Standard TradingView indicators',
  'advantages': 'Backed by HDFC Securities research\n'
                'Single app access to Indian and US stocks\n'
                'Clean mobile-first interface',
  'limitations': 'Newer platform compared with established algo-focused brokers\nNo public algo API focus',
  'customer_support': 'Email & phone support',
  'official_source_url': 'https://www.hdfcsky.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'MetaTrader 4',
  'publisher': 'MetaQuotes Ltd.',
  'pricing_model': 'Free',
  'region': 'Global',
  'category_slug': 'forex-trading',
  'extra_categories': ['algorithmic-trading'],
  'description': 'Industry-standard forex trading terminal with MQL4 Expert Advisors, custom indicators, and '
                 'mobile apps.',
  'detailed_description': 'MetaTrader 4 (MT4) by MetaQuotes remains one of the most widely adopted forex '
                          'platforms globally, supporting automated trading bots (Expert Advisors), 30+ '
                          'built-in indicators, and multi-broker connectivity.',
  'features': 'MQL4 algorithmic trading & Expert Advisors\n'
              '3 execution modes & 4 pending order types\n'
              'Interactive charts with 9 timeframes\n'
              'Strategy tester for backtesting EAs\n'
              'Cross-platform desktop, web & mobile',
  'important_notice': 'MetaQuotes provides the software terminal; you must connect a regulated forex broker '
                      'account separately.',
  'logo': 'metatrader-4.svg',
  'official_website': 'https://www.metatrader4.com',
  'featured': True,
  'verification_status': 'pending',
  'popularity_score': 92,
  'downloads': {'Windows': 'https://www.metatrader4.com/en/download',
                'macOS': 'https://www.metatrader4.com/en/download',
                'Web': 'https://www.metatrader4.com/en/download'},
  'is_broker': False,
  'api_available': True,
  'api_docs_url': None,
  'algo_support': True,
  'beginner_friendly': False,
  'open_source': False,
  'supported_markets': 'Global Forex & CFDs (via broker)',
  'trading_segments': 'Forex, CFDs, Metals',
  'charting_features': 'Multi-chart desktop & mobile terminals (9 timeframes)',
  'technical_indicators': '30+ built-in + thousands of MQL4 custom indicators',
  'advantages': 'Huge library of MQL4 Expert Advisors (EAs)\n'
                'Lightweight and runs smoothly on older PCs\n'
                'Supported by hundreds of global forex brokers',
  'limitations': '32-bit legacy architecture compared to MT5\n'
                 'Fewer timeframes and no native stock/futures exchange depth',
  'customer_support': 'MetaQuotes MQL community & broker support',
  'official_source_url': 'https://www.metatrader4.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'MetaTrader 5',
  'publisher': 'MetaQuotes Ltd.',
  'pricing_model': 'Free',
  'region': 'Global',
  'category_slug': 'forex-trading',
  'extra_categories': ['algorithmic-trading', 'desktop-trading-software'],
  'description': 'Multi-asset institutional trading platform supporting Forex, Stocks, Futures, and MQL5 '
                 'algorithmic bots.',
  'detailed_description': 'MetaTrader 5 (MT5) upgrades the MetaTrader engine with 64-bit multi-threaded '
                          'backtesting, Depth of Market (DOM), 21 timeframes, economic calendar, and MQL5 '
                          'object-oriented strategy scripting.',
  'features': 'Multi-asset: Forex, Stocks, Futures & CFDs\n'
              '21 timeframes & 80+ technical indicators\n'
              'Multi-threaded MQL5 Strategy Tester\n'
              'Built-in Economic Calendar & Depth of Market\n'
              'Native Windows, macOS, Linux & Web terminals',
  'important_notice': 'Verify broker regulation in your jurisdiction before trading leveraged forex or CFD '
                      'products.',
  'logo': 'metatrader-5.svg',
  'official_website': 'https://www.metatrader5.com',
  'featured': True,
  'verification_status': 'pending',
  'popularity_score': 94,
  'downloads': {'Windows': 'https://www.metatrader5.com/en/download',
                'macOS': 'https://www.metatrader5.com/en/download',
                'Web': 'https://www.metatrader5.com/en/download'},
  'is_broker': False,
  'api_available': True,
  'api_docs_url': 'https://www.mql5.com/en/docs',
  'algo_support': True,
  'beginner_friendly': False,
  'open_source': False,
  'supported_markets': 'Global Forex, Stocks, Futures & CFDs (via broker)',
  'trading_segments': 'Forex, Equities, Futures, CFDs',
  'charting_features': '21 timeframes, Depth of Market & multi-asset charts',
  'technical_indicators': '80+ built-in + MQL5 custom indicators',
  'advantages': '64-bit multi-threaded Strategy Tester\n'
                'Supports Python integration and MQL5 object-oriented bots\n'
                'Free software terminal across desktop, web & mobile',
  'limitations': 'Requires connecting a separate regulated broker\nSteeper learning curve for beginners',
  'customer_support': 'MQL5 documentation & broker support',
  'official_source_url': 'https://www.metatrader5.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'cTrader',
  'publisher': 'Spotware Systems',
  'pricing_model': 'Free',
  'region': 'Global',
  'category_slug': 'forex-trading',
  'extra_categories': [],
  'description': 'Modern ECN/STP forex and CFD platform by Spotware featuring Level II pricing and C# cBots.',
  'detailed_description': 'cTrader is engineered for transparency and fast execution, offering Level II '
                          'Depth of Market, detachable charts, integrated copy trading, and C#-based '
                          'algorithmic automation via cTrader Automate.',
  'features': 'Level II Depth of Market (DoM) pricing\n'
              'cTrader Automate with C# cBots & indicators\n'
              'Advanced risk protection & quick-trade modes\n'
              'Detachable multi-chart workspaces\n'
              'Built-in cTrader Copy social platform',
  'important_notice': "Available through Spotware's official download portal and participating cTrader "
                      'brokers.',
  'logo': 'ctrader.svg',
  'official_website': 'https://ctrader.com',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 84,
  'downloads': {'Windows': 'https://ctrader.com/download',
                'macOS': 'https://ctrader.com/download',
                'Web': 'https://ctrader.com/download'},
  'is_broker': False,
  'api_available': True,
  'api_docs_url': 'https://help.ctrader.com/ctrader-algo/',
  'algo_support': True,
  'beginner_friendly': False,
  'open_source': False,
  'supported_markets': 'Global Forex & CFDs (via ECN/STP brokers)',
  'trading_segments': 'Forex, Metals, Indices, CFDs',
  'charting_features': 'Detachable multi-monitor charts & Level II DoM',
  'technical_indicators': '70+ built-in + C# custom indicators',
  'advantages': 'Clean modern UI with Level II Depth of Market\n'
                'cTrader Automate uses standard C#\n'
                'Built-in cTrader Copy trading',
  'limitations': 'Fewer brokers support cTrader than MetaTrader\n'
                 'Requires a supporting cTrader broker account',
  'customer_support': 'Spotware help portal & broker desk',
  'official_source_url': 'https://ctrader.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'CoinDCX',
  'publisher': 'Neblio Technologies Pvt. Ltd.',
  'pricing_model': 'Freemium',
  'region': 'India',
  'category_slug': 'cryptocurrency-trading',
  'extra_categories': [],
  'description': 'FIU-registered Indian cryptocurrency exchange for spot trading, futures, SIPs, and Web3 '
                 'access.',
  'detailed_description': 'CoinDCX enables users in India to buy, sell, and trade 500+ crypto tokens in INR '
                          'with instant bank transfers, crypto SIPs, futures markets, and '
                          'institutional-grade custody controls.',
  'features': '500+ crypto assets & INR trading pairs\n'
              'Crypto SIPs & automated recurring buys\n'
              'Pro order books & CoinDCX Futures\n'
              'FIU-IND registered compliance framework\n'
              'Portfolio tracker & tax reporting support',
  'important_notice': 'Crypto products and NFTs are unregulated and can be highly risky. Verify local tax '
                      'and regulatory rules.',
  'logo': 'coindcx.svg',
  'official_website': 'https://coindcx.com',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 82,
  'downloads': {'Web': 'https://coindcx.com',
                'Android': 'https://play.google.com/store/apps/details?id=com.coindcx.btc'},
  'is_broker': False,
  'api_available': True,
  'api_docs_url': None,
  'algo_support': True,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'India & Global Crypto',
  'trading_segments': 'Spot Crypto, Crypto Futures, Crypto SIPs',
  'charting_features': 'TradingView embedded web charts',
  'technical_indicators': 'Standard TradingView indicators',
  'advantages': 'INR onboarding and FIU-IND registration\n'
                'Supports Crypto SIPs and spot/futures\n'
                'Web and Android mobile apps',
  'limitations': 'Crypto assets carry high volatility and local tax rules\n'
                 'Verify withdrawal rules and fees on coindcx.com',
  'customer_support': '24/7 support ticket center',
  'official_source_url': 'https://coindcx.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'CoinSwitch',
  'publisher': 'Bitcipher Labs LLP',
  'pricing_model': 'Freemium',
  'region': 'India',
  'category_slug': 'cryptocurrency-trading',
  'extra_categories': [],
  'description': 'Indian crypto investing and Pro trading aggregator connecting multiple liquidity pools.',
  'detailed_description': 'CoinSwitch offers both an easy mobile experience for beginners and CoinSwitch PRO '
                          'for active traders seeking unified order books across exchanges and API trading.',
  'features': 'CoinSwitch PRO multi-exchange order book\n'
              'INR deposits and instant execution\n'
              'Rupee-cost averaging & watchlist alerts\n'
              'API trading for algorithmic crypto bots\n'
              'Portfolio profit & loss breakdown',
  'important_notice': 'Cryptocurrency trading carries high volatility risk. Access only through '
                      'coinswitch.co.',
  'logo': 'coinswitch.svg',
  'official_website': 'https://coinswitch.co',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 79,
  'downloads': {'Web': 'https://coinswitch.co/pro/',
                'Android': 'https://play.google.com/store/apps/details?id=com.coinswitch.kuber'},
  'is_broker': False,
  'api_available': True,
  'api_docs_url': None,
  'algo_support': True,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'India Crypto',
  'trading_segments': 'Spot Crypto, CoinSwitch PRO multi-exchange',
  'charting_features': 'TradingView charts inside CoinSwitch PRO',
  'technical_indicators': 'Standard technical indicators',
  'advantages': 'Aggregates liquidity across multiple crypto order books\n'
                'Simple app for beginners plus PRO web mode\n'
                'API trading available',
  'limitations': 'Primarily tailored to Indian INR residents\n'
                 'Verify asset withdrawal support before depositing',
  'customer_support': 'In-app support portal',
  'official_source_url': 'https://coinswitch.co',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Binance',
  'publisher': 'Binance Holdings',
  'pricing_model': 'Freemium',
  'region': 'Global',
  'category_slug': 'cryptocurrency-trading',
  'extra_categories': [],
  'description': 'Global cryptocurrency exchange offering deep liquidity, spot, futures, earn products, and '
                 'desktop/mobile apps.',
  'detailed_description': 'Binance provides high-throughput matching engines, hundreds of trading pairs, '
                          'TradingView-powered charts, P2P markets, and native applications across Windows, '
                          'macOS, Linux, Android, iOS, and Web.',
  'features': 'Deep global spot & futures liquidity\n'
              'Native Desktop, Web & Mobile apps\n'
              'Advanced TradingView charting & APIs\n'
              'Hardware key & 2FA account security\n'
              'SAFU emergency insurance fund',
  'important_notice': 'Product availability varies by country/region. Verify regional compliance before '
                      'onboarding.',
  'logo': 'binance.svg',
  'official_website': 'https://www.binance.com',
  'featured': True,
  'verification_status': 'pending',
  'popularity_score': 96,
  'downloads': {'Windows': 'https://www.binance.com/en/download',
                'macOS': 'https://www.binance.com/en/download',
                'Android': 'https://play.google.com/store/apps/details?id=com.binance.dev',
                'Web': 'https://www.binance.com'},
  'is_broker': False,
  'api_available': True,
  'api_docs_url': 'https://www.binance.com/en/binance-api',
  'algo_support': True,
  'beginner_friendly': False,
  'open_source': False,
  'supported_markets': 'Global Crypto',
  'trading_segments': 'Spot, Margin, Futures, Options, P2P',
  'charting_features': 'Native desktop & web TradingView charts',
  'technical_indicators': '100+ indicators & order-book depth',
  'advantages': 'Deep global liquidity across hundreds of pairs\n'
                'Native Windows, macOS, Android & Web apps\n'
                'Comprehensive REST & WebSocket APIs',
  'limitations': 'Product availability and regulatory access depend on country\n'
                 'Complex interface for complete beginners',
  'customer_support': '24/7 live chat support',
  'official_source_url': 'https://www.binance.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Kraken',
  'publisher': 'Payward, Inc.',
  'pricing_model': 'Freemium',
  'region': 'Global',
  'category_slug': 'cryptocurrency-trading',
  'extra_categories': [],
  'description': 'Established security-focused cryptocurrency exchange with Kraken Pro order books and '
                 'margin trading.',
  'detailed_description': 'Founded in 2011, Kraken is known for transparent proof-of-reserves audits, Kraken '
                          'Pro advanced charting and order types, staking, and institutional-grade security.',
  'features': 'Kraken Pro advanced order-book interface\n'
              'Proof of Reserves cryptographic audits\n'
              'Spot, margin & futures markets\n'
              'Low-latency WebSocket & REST APIs\n'
              '24/7 live customer support',
  'important_notice': 'Always verify official kraken.com URLs and regional availability before funding an '
                      'account.',
  'logo': 'kraken.svg',
  'official_website': 'https://www.kraken.com',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 85,
  'downloads': {'Web': 'https://www.kraken.com'},
  'is_broker': False,
  'api_available': True,
  'api_docs_url': 'https://docs.kraken.com/',
  'algo_support': True,
  'beginner_friendly': False,
  'open_source': False,
  'supported_markets': 'Global Crypto',
  'trading_segments': 'Spot, Margin, Futures, Staking',
  'charting_features': 'Kraken Pro multi-pane TradingView charting',
  'technical_indicators': 'Full Kraken Pro technical suite',
  'advantages': 'Strong security track record & Proof of Reserves audits\n'
                'Low-latency WebSocket & REST APIs\n'
                '24/7 live human support',
  'limitations': 'Regional restrictions apply to certain margin/staking products\n'
                 'Pro terminal requires learning order book mechanics',
  'customer_support': '24/7 live chat & phone support',
  'official_source_url': 'https://www.kraken.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Coinbase',
  'publisher': 'Coinbase Global, Inc.',
  'pricing_model': 'Freemium',
  'region': 'US & Global',
  'category_slug': 'cryptocurrency-trading',
  'extra_categories': [],
  'description': 'Publicly traded US cryptocurrency platform with Coinbase Advanced trading tools and mobile '
                 'apps.',
  'detailed_description': 'Coinbase combines consumer-friendly crypto onboarding with Coinbase Advanced, '
                          'giving active traders TradingView-powered charts, limit/stop orders, and lower '
                          'maker/taker fee tiers.',
  'features': 'Coinbase Advanced low-fee order books\n'
              'Publicly listed (NASDAQ: COIN) transparency\n'
              'TradingView charting & API access\n'
              'Hardware key & vault security controls\n'
              'Official Android, iOS & Web apps',
  'important_notice': 'Check supported countries and fee schedules on coinbase.com.',
  'logo': 'coinbase.svg',
  'official_website': 'https://www.coinbase.com',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 89,
  'downloads': {'Web': 'https://www.coinbase.com',
                'Android': 'https://play.google.com/store/apps/details?id=com.coinbase.android',
                'iOS': 'https://apps.apple.com/us/app/coinbase-buy-crypto-stocks/id886427730'},
  'is_broker': False,
  'api_available': True,
  'api_docs_url': 'https://docs.cdp.coinbase.com/',
  'algo_support': True,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'US & Global Crypto',
  'trading_segments': 'Spot Crypto, Coinbase Advanced, Derivatives (eligible regions)',
  'charting_features': 'TradingView charts inside Coinbase Advanced',
  'technical_indicators': '100+ indicators in Advanced view',
  'advantages': 'Publicly listed US company transparency\n'
                'Easy beginner mode plus Coinbase Advanced order books\n'
                'Official Android, iOS, Web & Developer APIs',
  'limitations': 'Simple buy/sell spreads are higher than Coinbase Advanced maker/taker fees\n'
                 'Asset availability varies by jurisdiction',
  'customer_support': 'Help center, live chat & phone',
  'official_source_url': 'https://www.coinbase.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Sensibull',
  'publisher': 'Riskilla Software Technologies',
  'pricing_model': 'Freemium',
  'region': 'India',
  'category_slug': 'options-trading',
  'extra_categories': [],
  'description': "India's popular options trading platform featuring strategy builders, Greeks, OI charts, "
                 'and broker sync.',
  'detailed_description': 'Sensibull helps options traders design, analyze, and execute multi-leg strategies '
                          'with real-time Option Chains, Payoff Graphs, Open Interest analysis, and Verified '
                          'by Sensibull P&L sharing.',
  'features': 'Interactive Option Strategy Builder & Payoff\n'
              'Real-time Greeks, IV & OI Change charts\n'
              'Virtual Trading / Paper Trading mode\n'
              'Direct integration with major Indian brokers\n'
              'Verified P&L & FII/DII data tracking',
  'important_notice': 'Options trading involves high risk. Sensibull connects to supported broker accounts '
                      'for order execution.',
  'logo': 'sensibull.svg',
  'official_website': 'https://sensibull.com',
  'featured': True,
  'verification_status': 'pending',
  'popularity_score': 91,
  'downloads': {'Web': 'https://sensibull.com'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': False,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'India (NSE F&O)',
  'trading_segments': 'Index & Stock Options',
  'charting_features': 'Interactive payoff diagrams & OI/IV charts',
  'technical_indicators': 'Greeks, IV Percentile, PCR & OI Change',
  'advantages': 'Clear visual option payoff builder\n'
                'Paper trading / virtual options practice\n'
                'Integrated directly with major Indian brokers',
  'limitations': 'Free features are wider for partner broker users; full tools require subscription\n'
                 'Focused on Indian NSE F&O',
  'customer_support': 'Email & support desk',
  'official_source_url': 'https://sensibull.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Opstra',
  'publisher': 'Definedge Solutions',
  'pricing_model': 'Freemium',
  'region': 'India',
  'category_slug': 'options-trading',
  'extra_categories': [],
  'description': 'Options analytics and strategy simulation platform by Definedge with volatility cones and '
                 'backtesting.',
  'detailed_description': 'Opstra provides deep derivatives analytics including Strategy Simulator, '
                          'Volatility Skew, Straddle/Strangle charts, Open Interest heatmaps, and options '
                          'portfolio tracking.',
  'features': 'Historical Options Simulator & Backtester\n'
              'IV Percentile, Volatility Skew & Cone\n'
              'Multi-leg Payoff Builder with Greeks\n'
              'Futures & Options OI dashboard\n'
              'Web & official Android companion app',
  'important_notice': 'Opstra is an analytical platform by Definedge; check subscription tiers on '
                      'opstra.definedge.com.',
  'logo': 'opstra.svg',
  'official_website': 'https://opstra.definedge.com',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 84,
  'downloads': {'Web': 'https://opstra.definedge.com',
                'Android': 'https://play.google.com/store/apps/details?id=com.definedge.opstra'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': False,
  'beginner_friendly': False,
  'open_source': False,
  'supported_markets': 'India (NSE F&O)',
  'trading_segments': 'Options Analytics & Strategy Simulation',
  'charting_features': 'Payoff charts, Volatility Skew & Cone, Straddle charts',
  'technical_indicators': 'Greeks, IV Rank/Percentile, OI Heatmaps',
  'advantages': 'Historical Options Simulator for backtesting strategies\n'
                'Rich volatility skew and term-structure analytics\n'
                'Web + official Android companion app',
  'limitations': 'Advanced simulator features require a paid Definedge/Opstra plan\n'
                 'Best suited for traders already familiar with option Greeks',
  'customer_support': 'Definedge support desk',
  'official_source_url': 'https://opstra.definedge.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Definedge',
  'publisher': 'Definedge Securities',
  'pricing_model': 'Discount Broker',
  'region': 'India',
  'category_slug': 'options-trading',
  'extra_categories': [],
  'description': 'Comprehensive trading ecosystem offering Zone, RZone, and Point & Figure / Renko charting '
                 'suites.',
  'detailed_description': 'Definedge Securities delivers specialized noiseless charting (Point & Figure, '
                          'Renko, Kagi), options tools, scanners, and multi-asset execution via its Zone '
                          'trading platform.',
  'features': 'Point & Figure, Renko & Heikin-Ashi tools\n'
              'Zone web & mobile execution terminal\n'
              'RZone technical & fundamental scanners\n'
              'Breadth indicators & relative strength matrices\n'
              'Integrated educational ecosystem',
  'important_notice': 'Review SEBI registration and product documentation on definedge.com.',
  'logo': 'definedge.svg',
  'official_website': 'https://www.definedge.com',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 78,
  'downloads': {'Web': 'https://www.definedge.com',
                'Android': 'https://play.google.com/store/apps/details?id=com.definedge.zone'},
  'is_broker': True,
  'api_available': True,
  'api_docs_url': None,
  'algo_support': True,
  'beginner_friendly': False,
  'open_source': False,
  'supported_markets': 'India (NSE, BSE, MCX)',
  'trading_segments': 'Equity, F&O, Commodity, Currency',
  'charting_features': 'Point & Figure, Renko, Kagi, Line Break & Candlesticks',
  'technical_indicators': 'Noiseless charting indicators & breadth matrices',
  'advantages': 'Unmatched Point & Figure and Renko tooling\n'
                'RZone multi-market technical scanners\n'
                'Combined broker execution and analytical ecosystem',
  'limitations': 'Unique noiseless charting methodology has a learning curve\nIndian markets only',
  'customer_support': 'Support portal & educational community',
  'official_source_url': 'https://www.definedge.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Quantsapp',
  'publisher': 'Quantsapp Pvt. Ltd.',
  'pricing_model': 'Freemium',
  'region': 'India',
  'category_slug': 'options-trading',
  'extra_categories': [],
  'description': 'Data-driven options analytics platform for real-time OI, Trap Indicator, Order Book, and '
                 'Option Triggers.',
  'detailed_description': 'Quantsapp equips F&O traders with proprietary tools like Option Architect, '
                          'Built-up scanners, Gamma/Theta dashboards, and real-time Bid-Ask analytics.',
  'features': 'Real-time Option Chain & Greeks\n'
              'Option Architect strategy payoff tool\n'
              'OI Built-up & Trap Indicator\n'
              'Order & Trade Book analytics\n'
              'Backtesting & historical F&O data',
  'important_notice': 'Verify plan availability and official downloads on quantsapp.com.',
  'logo': 'quantsapp.svg',
  'official_website': 'https://www.quantsapp.com',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 80,
  'downloads': {'Web': 'https://www.quantsapp.com'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': False,
  'beginner_friendly': False,
  'open_source': False,
  'supported_markets': 'India (NSE F&O)',
  'trading_segments': 'Options Analytics & Order Flow',
  'charting_features': 'Option Architect payoffs, OI Built-up & Trap charts',
  'technical_indicators': 'Greeks, Gamma/Theta dashboards, Bid-Ask flow',
  'advantages': 'Detailed real-time OI built-up and order-book analytics\n'
                'Option Architect strategy modeling\n'
                'Historical F&O data backtesting',
  'limitations': 'Most real-time pro analytics require paid plans\nIndian derivatives market only',
  'customer_support': 'Support email & in-app help',
  'official_source_url': 'https://www.quantsapp.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'TradingView',
  'publisher': 'TradingView, Inc.',
  'pricing_model': 'Freemium',
  'region': 'Global',
  'category_slug': 'trading-analysis-tools',
  'extra_categories': ['forex-trading', 'trading-journals-and-backtesting'],
  'description': 'World-leading charting platform, Pine Script backtesting engine, market screener, and '
                 'trader community.',
  'detailed_description': 'TradingView brings global market data across equities, forex, crypto, futures, '
                          'and indices into one ultra-responsive charting workspace with Pine Script '
                          'programming, Bar Replay backtesting, and broker connections.',
  'features': 'Pine Script custom indicators & strategy backtesting\n'
              'Bar Replay for historical trade simulation\n'
              'Multi-asset global stock, forex & crypto screeners\n'
              'Real-time server-side price & webhook alerts\n'
              'Available across Web, Desktop & Mobile',
  'important_notice': 'Free tier includes ads and basic limits; paid plans unlock multi-chart layouts and '
                      'deeper replay history.',
  'logo': 'tradingview.svg',
  'official_website': 'https://www.tradingview.com',
  'featured': True,
  'verification_status': 'pending',
  'popularity_score': 99,
  'downloads': {'Web': 'https://www.tradingview.com',
                'Windows': 'https://www.tradingview.com/desktop/',
                'macOS': 'https://www.tradingview.com/desktop/'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': True,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'Global Equities, Forex, Crypto, Futures, Indices',
  'trading_segments': 'Multi-Asset Charting, Screeners & Broker Integration',
  'charting_features': 'Multi-chart synced layouts, Bar Replay & Pine Script',
  'technical_indicators': '400+ built-in & 100,000+ community Pine indicators',
  'advantages': 'Industry-benchmark multi-asset charting across Web and Desktop\n'
                'Pine Script strategy backtesting and webhook alerts\n'
                'Global stock, forex, and crypto screeners',
  'limitations': 'Free plan limits indicators per chart and multi-chart tabs\n'
                 'Real-time exchange data for some markets requires add-ons',
  'customer_support': 'Help center & ticket support for paid plans',
  'official_source_url': 'https://www.tradingview.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Chartink',
  'publisher': 'Chartink',
  'pricing_model': 'Freemium',
  'region': 'India',
  'category_slug': 'trading-analysis-tools',
  'extra_categories': [],
  'description': 'Fast technical stock screener and custom alert scanner for NSE equities and intraday '
                 'setups.',
  'detailed_description': 'Chartink lets traders build complex multi-timeframe technical scans without '
                          'writing code, create custom dashboards, and receive real-time SMS/email/webhook '
                          'scan alerts.',
  'features': 'No-code technical stock scanner builder\n'
              'Multi-timeframe intraday & EOD filters\n'
              'Atlas custom market breadth dashboards\n'
              'Real-time scan alerts & webhook triggers\n'
              'Backtest scan hit rates historically',
  'important_notice': 'Chartink operates natively as a responsive web application at chartink.com.',
  'logo': 'chartink.svg',
  'official_website': 'https://chartink.com',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 87,
  'downloads': {'Web': 'https://chartink.com'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': False,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'India (NSE)',
  'trading_segments': 'Equity Technical Scanning',
  'charting_features': 'Atlas market breadth dashboards & basic charts',
  'technical_indicators': 'Multi-timeframe technical scan conditions',
  'advantages': 'Zero-code technical screener builder\n'
                'Fast intraday and EOD NSE scans\n'
                'Webhook/SMS alerts on paid plans',
  'limitations': 'Free tier updates on delayed/periodic intervals rather than real-time tick alerts\n'
                 'Web browser only',
  'customer_support': 'Support email & forum',
  'official_source_url': 'https://chartink.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Screener.in',
  'publisher': 'Mittal Analytics Pvt. Ltd.',
  'pricing_model': 'Freemium',
  'region': 'India',
  'category_slug': 'trading-analysis-tools',
  'extra_categories': [],
  'description': 'Clean fundamental analysis and stock screening tool for Indian listed companies.',
  'detailed_description': 'Screener.in delivers 10+ years of financial statements, quarterly results, '
                          'balance sheets, peer comparisons, conference call transcripts, and custom ratio '
                          'queries.',
  'features': '10+ years of historical financial ratios\n'
              'Custom fundamental query builder\n'
              'Quarterly results & shareholding patterns\n'
              'Excel export with custom templates\n'
              'Fast, distraction-free web interface',
  'important_notice': 'Screener.in is an official web platform; avoid unofficial third-party wrapper apps.',
  'logo': 'screener.svg',
  'official_website': 'https://www.screener.in',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 90,
  'downloads': {'Web': 'https://www.screener.in'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': False,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'India (NSE, BSE)',
  'trading_segments': 'Fundamental Equity Research',
  'charting_features': 'Price/PE/Volume historical overlays',
  'technical_indicators': 'Fundamental financial ratios & custom queries',
  'advantages': 'Clean 10+ year financial statements and peer tables\n'
                'Custom fundamental ratio screening language\n'
                'Fast, distraction-free web app',
  'limitations': 'Focused on fundamental analysis, not intraday trading\nIndian listed companies only',
  'customer_support': 'Email support & documentation',
  'official_source_url': 'https://www.screener.in',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Trendlyne',
  'publisher': 'Giskard Datatech Pvt. Ltd.',
  'pricing_model': 'Freemium',
  'region': 'India',
  'category_slug': 'trading-analysis-tools',
  'extra_categories': [],
  'description': 'Equity research, DVM stock scores, superstar portfolio tracking, and technical screeners.',
  'detailed_description': 'Trendlyne combines fundamental Durability-Valuation-Momentum (DVM) scores with '
                          'F&O heatmaps, insider/bulk deal trackers, and broker consensus reports.',
  'features': 'Proprietary DVM stock scoring engine\n'
              'Superstar & institutional investor portfolios\n'
              'Custom fundamental + technical screeners\n'
              'Forecaster earnings & analyst targets\n'
              'Alerts for bulk/block deals & results',
  'important_notice': 'Verify official Trendlyne links on trendlyne.com.',
  'logo': 'trendlyne.svg',
  'official_website': 'https://trendlyne.com',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 80,
  'downloads': {'Web': 'https://trendlyne.com'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': False,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'India (NSE, BSE)',
  'trading_segments': 'Equity Research, Screeners & F&O Heatmaps',
  'charting_features': 'Price charts with valuation & shareholding overlays',
  'technical_indicators': 'DVM scores, technical & fundamental screeners',
  'advantages': 'Combines fundamental DVM scoring with technical screeners\n'
                'Tracks superstar investor portfolios and bulk deals\n'
                'Analyst consensus & earnings trackers',
  'limitations': 'Full exports and custom alerts require paid membership\nIndian equity focus',
  'customer_support': 'Email support & help guides',
  'official_source_url': 'https://trendlyne.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Investing.com',
  'publisher': 'Fusion Media Ltd.',
  'pricing_model': 'Freemium',
  'region': 'Global',
  'category_slug': 'trading-analysis-tools',
  'extra_categories': [],
  'description': 'Global financial portal providing real-time quotes, economic calendar, earnings, and '
                 'mobile market apps.',
  'detailed_description': 'Investing.com covers global indices, stocks, commodities, bonds, forex, and '
                          'cryptocurrencies alongside a widely used real-time Economic Calendar and '
                          'portfolio watchlist tools.',
  'features': 'Real-time global Economic Calendar\n'
              'Live quotes for stocks, forex & commodities\n'
              'Technical summaries & pivot points\n'
              'Earnings, dividend & IPO calendars\n'
              'Official Android & iOS companion apps',
  'important_notice': 'Investing.com website uses Cloudflare protection; mobile app downloads are verified '
                      'via official app stores.',
  'logo': 'investing.svg',
  'official_website': 'https://www.investing.com',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 86,
  'downloads': {'Web': 'https://www.investing.com',
                'Android': 'https://play.google.com/store/apps/details?id=com.fusionmedia.investing',
                'iOS': 'https://apps.apple.com/us/app/investing-com-stock-market/id909998122'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': False,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'Global Stocks, Forex, Commodities, Crypto, Bonds',
  'trading_segments': 'Market Quotes, Economic Calendar & News',
  'charting_features': 'Interactive web & mobile HTML5 charts',
  'technical_indicators': 'Technical summaries, pivot points & moving averages',
  'advantages': 'Widely used real-time global Economic Calendar\n'
                'Covers global indices, yields, commodities & currencies\n'
                'Official Android & iOS companion apps',
  'limitations': 'Ad-supported free tier\nNot an execution brokerage platform',
  'customer_support': 'Help center',
  'official_source_url': 'https://www.investing.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'AlgoTest',
  'publisher': 'AlgoTest Technologies',
  'pricing_model': 'Freemium',
  'region': 'India',
  'category_slug': 'algorithmic-trading',
  'extra_categories': [],
  'description': 'No-code options backtesting, forward testing, and multi-broker algo execution platform.',
  'detailed_description': 'AlgoTest lets systematic options traders test time-based and indicator-based '
                          'strategies against historical minute-level data before deploying live across 25+ '
                          'Indian brokers.',
  'features': '1-minute historical Indian F&O backtesting\n'
              'No-code multi-leg options strategy builder\n'
              'Simulator & Forward Testing paper mode\n'
              'Signals integration with TradingView webhooks\n'
              'Multi-broker live execution support',
  'important_notice': 'Past backtest performance does not guarantee future live trading results. Manage '
                      'slippage and risk carefully.',
  'logo': 'algotest.svg',
  'official_website': 'https://algotest.in',
  'featured': True,
  'verification_status': 'pending',
  'popularity_score': 88,
  'downloads': {'Web': 'https://algotest.in'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': True,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'India (NSE F&O)',
  'trading_segments': 'Options Backtesting & Automated Execution',
  'charting_features': 'Equity curves, drawdown charts & payoff graphs',
  'technical_indicators': 'Time-based & indicator-based F&O triggers',
  'advantages': 'No-code 1-minute historical Indian F&O backtesting\n'
                'TradingView webhook signals to live broker orders\n'
                'Forward testing / paper mode included',
  'limitations': 'Live execution and heavy backtests use credit/subscription plans\n'
                 'Indian derivatives market only',
  'customer_support': 'Community Discord, Telegram & support desk',
  'official_source_url': 'https://algotest.in',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Streak',
  'publisher': 'Streak Tech Pvt. Ltd.',
  'pricing_model': 'Subscription',
  'region': 'India',
  'category_slug': 'algorithmic-trading',
  'extra_categories': [],
  'description': 'No-code systematic strategy creation, backtesting, and technical scanner platform.',
  'detailed_description': 'Streak empowers retail traders to create, backtest, and deploy rule-based '
                          'strategies across equities, futures, and commodities without writing code.',
  'features': 'Visual no-code strategy builder\n'
              'Fast historical backtesting engine\n'
              'Real-time technical scanners\n'
              '1-click actionable trade notifications\n'
              'Supports major Indian broker logins',
  'important_notice': 'Check broker compatibility and subscription requirements on streak.tech.',
  'logo': 'streak.svg',
  'official_website': 'https://www.streak.tech',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 83,
  'downloads': {'Web': 'https://www.streak.tech'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': True,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'India (NSE, MCX)',
  'trading_segments': 'Equity, Futures & Commodity Systematic Trading',
  'charting_features': 'Backtest P&L curves & technical charts',
  'technical_indicators': '70+ technical indicators in visual builder',
  'advantages': 'Beginner-friendly no-code rule builder\n'
                'Fast historical backtesting & technical scanners\n'
                'Actionable order notifications linked to supported brokers',
  'limitations': 'Requires supported broker login and paid plan for live deployments\n'
                 'Semi-automated confirmation workflow per exchange rules',
  'customer_support': 'Help docs & email support',
  'official_source_url': 'https://www.streak.tech',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'QuantConnect',
  'publisher': 'QuantConnect Corporation',
  'pricing_model': 'Freemium',
  'region': 'Global',
  'category_slug': 'algorithmic-trading',
  'extra_categories': [],
  'description': 'Institutional cloud algorithmic trading platform powered by the open-source LEAN engine in '
                 'Python and C#.',
  'detailed_description': 'QuantConnect provides petabytes of tick and minute financial datasets, cloud '
                          'research notebooks, parameter optimization, and live brokerage execution for '
                          'quants and algo developers.',
  'features': 'Python & C# strategy development (LEAN)\n'
              'Equities, Options, Futures, Forex & Crypto data\n'
              'Cloud backtesting & walk-forward optimization\n'
              'Interactive Jupyter research notebooks\n'
              'Live deployment to supported brokers',
  'important_notice': 'Designed for quantitative developers comfortable with Python or C#.',
  'logo': 'quantconnect.svg',
  'official_website': 'https://www.quantconnect.com',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 85,
  'downloads': {'Web': 'https://www.quantconnect.com'},
  'is_broker': False,
  'api_available': True,
  'api_docs_url': 'https://www.quantconnect.com/docs/v2',
  'algo_support': True,
  'beginner_friendly': False,
  'open_source': True,
  'supported_markets': 'Global Equities, Options, Futures, Forex, Crypto',
  'trading_segments': 'Institutional & Retail Quantitative Algos',
  'charting_features': 'Research Jupyter notebooks & backtest tear sheets',
  'technical_indicators': '100+ LEAN indicators + custom Python/C# math',
  'advantages': 'Open-source LEAN algorithmic trading engine\n'
                'Deep tick/minute historical market datasets\n'
                'Supports Python and C# with cloud optimization',
  'limitations': 'Requires programming proficiency in Python or C#\n'
                 'Cloud compute nodes and live trading tiers are paid',
  'customer_support': 'Extensive docs, forum & paid support',
  'official_source_url': 'https://www.quantconnect.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'NinjaTrader',
  'publisher': 'NinjaTrader Group, LLC',
  'pricing_model': 'Freemium',
  'region': 'US & Global',
  'category_slug': 'desktop-trading-software',
  'extra_categories': ['algorithmic-trading'],
  'description': 'High-performance futures trading software with Order Flow+, advanced charting, and '
                 'NinjaScript C# automation.',
  'detailed_description': 'NinjaTrader combines a dedicated Windows desktop terminal and modern web/mobile '
                          'access for futures traders, featuring Market Replay, SuperDOM, and thousands of '
                          'ecosystem indicators.',
  'features': 'SuperDOM & Chart Trader fast execution\n'
              'Order Flow+ volumetric & footprint bars\n'
              'NinjaScript (C#) automated strategy engine\n'
              'Historical Market Replay simulation\n'
              'Large ecosystem of third-party add-ons',
  'important_notice': 'Desktop installer access is provided inside the official NinjaTrader account portal.',
  'logo': 'ninjatrader.svg',
  'official_website': 'https://ninjatrader.com',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 84,
  'downloads': {'Windows': 'https://account.ninjatrader.com', 'Web': 'https://account.ninjatrader.com'},
  'is_broker': True,
  'api_available': True,
  'api_docs_url': None,
  'algo_support': True,
  'beginner_friendly': False,
  'open_source': False,
  'supported_markets': 'US & Global Futures',
  'trading_segments': 'Futures, Micro Futures, CFDs (select regions)',
  'charting_features': 'SuperDOM, Order Flow+ footprint & Market Replay',
  'technical_indicators': '100+ built-in + NinjaScript C# ecosystem',
  'advantages': 'Purpose-built high-speed Windows futures terminal\n'
                'Market Replay and Order Flow+ volumetric bars\n'
                'Huge third-party NinjaScript indicator ecosystem',
  'limitations': 'Native desktop client is Windows-only\n'
                 'Advanced Order Flow+ tools require lifetime/higher tier license',
  'customer_support': '24-hour emergency trade desk & support portal',
  'official_source_url': 'https://ninjatrader.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Thinkorswim',
  'publisher': 'Charles Schwab & Co.',
  'pricing_model': 'Free',
  'region': 'US & Global',
  'category_slug': 'desktop-trading-software',
  'extra_categories': [],
  'description': 'Professional desktop and web trading platform by Charles Schwab with thinkScript and '
                 'paperMoney.',
  'detailed_description': 'Thinkorswim provides institutional-grade charting, options probability modeling, '
                          'custom thinkScript studies, Market Maker Move analytics, and risk-free paperMoney '
                          'simulation.',
  'features': 'Advanced Options probability & analyze tab\n'
              'thinkScript custom indicators & scans\n'
              'paperMoney simulated trading environment\n'
              'Multi-monitor native Desktop & Web apps\n'
              'OnDemand historical market replay',
  'important_notice': 'Requires an eligible Charles Schwab / thinkorswim account depending on regional '
                      'availability.',
  'logo': 'thinkorswim.svg',
  'official_website': 'https://www.schwab.com/trading/thinkorswim/desktop',
  'featured': True,
  'verification_status': 'pending',
  'popularity_score': 90,
  'downloads': {'Windows': 'https://www.schwab.com/trading/thinkorswim/desktop',
                'macOS': 'https://www.schwab.com/trading/thinkorswim/desktop',
                'Web': 'https://trade.thinkorswim.com'},
  'is_broker': True,
  'api_available': True,
  'api_docs_url': None,
  'algo_support': True,
  'beginner_friendly': False,
  'open_source': False,
  'supported_markets': 'US Equities, Options, Futures, Forex',
  'trading_segments': 'Stocks, ETFs, Options, Futures, Forex',
  'charting_features': 'Multi-monitor native desktop + thinkScript studies',
  'technical_indicators': '400+ studies + custom thinkScript',
  'advantages': 'Institutional-grade options probability & Greeks tools\n'
                'paperMoney simulated trading & OnDemand replay\n'
                'Zero separate platform fee for Schwab clients',
  'limitations': 'Requires an eligible Charles Schwab account (availability varies by country)\n'
                 'Dense desktop interface takes time to master',
  'customer_support': 'Charles Schwab 24/7 trader support',
  'official_source_url': 'https://www.schwab.com/trading/thinkorswim/desktop',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'TradingView Desktop',
  'publisher': 'TradingView, Inc.',
  'pricing_model': 'Freemium',
  'region': 'Global',
  'category_slug': 'desktop-trading-software',
  'extra_categories': [],
  'description': 'Native desktop edition of TradingView built for multi-monitor setups, tabbed workspaces, '
                 'and lower latency.',
  'detailed_description': 'TradingView Desktop gives active traders dedicated OS-level windows, color-linked '
                          'multi-monitor tabs, hardware acceleration, and synced chart layouts without '
                          'browser clutter.',
  'features': 'Multi-monitor native window management\n'
              'Color-linked symbol syncing across tabs\n'
              'Hardware-accelerated chart rendering\n'
              'Windows, macOS & Linux installers\n'
              'Instant sync with TradingView cloud layouts',
  'important_notice': 'Download installers directly from tradingview.com/desktop.',
  'logo': 'tradingview-desktop.svg',
  'official_website': 'https://www.tradingview.com/desktop/',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 89,
  'downloads': {'Windows': 'https://www.tradingview.com/desktop/',
                'macOS': 'https://www.tradingview.com/desktop/'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': True,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'Global Multi-Asset',
  'trading_segments': 'Multi-Monitor Charting & Broker Connections',
  'charting_features': 'Color-linked multi-monitor tabs & hardware acceleration',
  'technical_indicators': 'Full TradingView & Pine Script library',
  'advantages': 'Dedicated OS app free of browser tab clutter\n'
                'Color-linked symbol syncing across multiple monitors\n'
                'Windows, macOS & Linux installers',
  'limitations': 'Requires a TradingView account; multi-chart sync limits follow your plan\n'
                 'Not a standalone broker',
  'customer_support': 'TradingView help center',
  'official_source_url': 'https://www.tradingview.com/desktop/',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'TradeZella',
  'publisher': 'TradeZella',
  'pricing_model': 'Subscription',
  'region': 'Global',
  'category_slug': 'trading-journals-and-backtesting',
  'extra_categories': [],
  'description': 'Modern trading journal and trade replay platform with automated broker sync and playbook '
                 'analytics.',
  'detailed_description': 'TradeZella helps traders uncover edge and behavioral leaks through automated '
                          'trade imports, tick-by-tick trade replay, Zella Score metrics, and structured '
                          'strategy playbooks.',
  'features': 'Automated broker & CSV trade syncing\n'
              'Tick-by-tick historical Trade Replay\n'
              'Playbook tagging & mistake tracking\n'
              'R-multiple, expectancy & drawdown analytics\n'
              'Cloud-based web workspace',
  'important_notice': 'Subscription-based web platform; verify broker sync compatibility at tradezella.com.',
  'logo': 'tradezella.svg',
  'official_website': 'https://www.tradezella.com',
  'featured': True,
  'verification_status': 'pending',
  'popularity_score': 87,
  'downloads': {'Web': 'https://app.tradezella.com'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': False,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'Global Stocks, Options, Futures, Forex, Crypto',
  'trading_segments': 'Trade Journaling & Tick Replay',
  'charting_features': 'Entry/exit chart plotting & Trade Replay',
  'technical_indicators': 'Expectancy, R-multiple, Zella Score & behavioral tags',
  'advantages': 'Automated broker sync and CSV imports\n'
                'Tick-by-tick Trade Replay for post-trade review\n'
                'Structured playbook and mistake analytics',
  'limitations': 'Paid subscription with no permanent free tier\nWeb browser application only',
  'customer_support': 'Help center & live chat',
  'official_source_url': 'https://www.tradezella.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'TraderSync',
  'publisher': 'TraderSync',
  'pricing_model': 'Subscription',
  'region': 'Global',
  'category_slug': 'trading-journals-and-backtesting',
  'extra_categories': [],
  'description': 'AI-powered trading journal supporting stocks, options, futures, and forex with automatic '
                 'broker imports.',
  'detailed_description': 'TraderSync analyzes thousands of trade attributes to identify your '
                          'highest-expectancy setups, trading times, and risk patterns across stocks, '
                          'options, forex, and crypto.',
  'features': '700+ broker integrations & auto-sync\n'
              'AI pattern feedback & simulator\n'
              'Detailed setup, mistake & tag reporting\n'
              'Intraday chart plotting of entries/exits\n'
              'Web dashboard for multi-asset journaling',
  'important_notice': 'Primary marketing site uses firewall protection; web app portal (my.tradersync.com) '
                      'verified active.',
  'logo': 'tradersync.svg',
  'official_website': 'https://tradersync.com',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 82,
  'downloads': {'Web': 'https://my.tradersync.com'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': False,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'Global Stocks, Options, Futures, Forex, Crypto',
  'trading_segments': 'Trade Journaling & Setup Analytics',
  'charting_features': 'Intraday trade execution plots & equity curves',
  'technical_indicators': 'Setup/mistake tags, win-rate & expectancy metrics',
  'advantages': 'Supports 700+ broker import formats\n'
                'Detailed setup, time-of-day, and mistake reporting\n'
                'Trade evaluator and simulator tools',
  'limitations': 'Subscription-based plans after trial\nMarketing homepage protected by strict WAF',
  'customer_support': 'Support portal & email',
  'official_source_url': 'https://tradersync.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'MyFxBook',
  'publisher': 'Myfxbook Ltd.',
  'pricing_model': 'Free',
  'region': 'Global',
  'category_slug': 'trading-journals-and-backtesting',
  'extra_categories': [],
  'description': 'Automated forex portfolio tracker, verified track record publisher, and economic calendar '
                 'suite.',
  'detailed_description': 'MyFxBook connects to MetaTrader and cTrader accounts to generate verified trading '
                          'statistics, drawdown curves, correlation tools, and forex community sentiment.',
  'features': 'Verified MetaTrader & cTrader account sync\n'
              'Drawdown, win-rate & profit factor analytics\n'
              'Currency correlation & volatility calculators\n'
              'Economic calendar & market sentiment\n'
              'Official Android mobile companion app',
  'important_notice': 'Main portal uses Cloudflare protection; verify domain spelling myfxbook.com before '
                      'connecting read-only investor passwords.',
  'logo': 'myfxbook.svg',
  'official_website': 'https://www.myfxbook.com',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 83,
  'downloads': {'Web': 'https://www.myfxbook.com',
                'Android': 'https://play.google.com/store/apps/details?id=com.myfxbook.forex'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': False,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'Global Forex',
  'trading_segments': 'Forex Account Auditing & Economic Calendar',
  'charting_features': 'Balance/equity/drawdown curves & correlation matrix',
  'technical_indicators': 'Profit factor, Sharpe, drawdown & sentiment',
  'advantages': 'Free verified track-record publishing for MT4/MT5/cTrader\n'
                'Currency correlation and pip/margin calculators\n'
                'Official Android mobile app',
  'limitations': 'Ad-supported free web interface\nMainly focused on forex/CFD accounts',
  'customer_support': 'Community forum & help desk',
  'official_source_url': 'https://www.myfxbook.com',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Zerodha Varsity',
  'publisher': 'Zerodha',
  'pricing_model': 'Free',
  'region': 'India',
  'category_slug': 'trading-learning-and-books',
  'extra_categories': [],
  'description': 'Free comprehensive stock market curriculum covering technical analysis, F&O, risk '
                 'management, and downloadable module PDFs.',
  'detailed_description': 'Zerodha Varsity is an open, ad-free collection of structured financial market '
                          'modules written in plain language—covering Stock Market Basics, Technical '
                          'Analysis, Fundamental Analysis, Futures Trading, Option Theory, and Trading '
                          'Systems, with downloadable chapter PDFs and mobile apps.',
  'features': '100% free open-access trading modules & PDFs\n'
              'Covers Equity, Technicals, Fundamentals & F&O\n'
              'Chapter quizzes and Varsity certification tests\n'
              'Official Android mobile learning app\n'
              'Zero paywalls or promotional clutter',
  'important_notice': 'Educational content only; does not constitute personalized investment advice.',
  'logo': 'zerodha-varsity.svg',
  'official_website': 'https://zerodha.com/varsity/',
  'featured': True,
  'verification_status': 'pending',
  'popularity_score': 97,
  'downloads': {'Web': 'https://zerodha.com/varsity/',
                'Android': 'https://play.google.com/store/apps/details?id=com.zerodha.varsity'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': False,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'India & General Market Principles',
  'trading_segments': 'Free Financial & Trading Education',
  'charting_features': 'Illustrated educational diagrams & examples',
  'technical_indicators': 'Teaches candlestick patterns, indicators & option Greeks',
  'advantages': '100% free, ad-free structured trading curriculum\n'
                'Downloadable chapter PDFs and mobile app\n'
                'Covers basics through quantitative/options theory',
  'limitations': 'Examples use Indian market symbols\nEducational resource only—not a trading terminal',
  'customer_support': 'Varsity comments & Q&A',
  'official_source_url': 'https://zerodha.com/varsity/',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'MQL5 Algorithmic Trading Book',
  'publisher': 'MetaQuotes Ltd.',
  'pricing_model': 'Free',
  'region': 'Global',
  'category_slug': 'trading-learning-and-books',
  'extra_categories': ['algorithmic-trading'],
  'description': 'Official free online book and technical documentation by MetaQuotes for coding trading '
                 'bots and indicators in MQL5.',
  'detailed_description': 'Published officially by MetaQuotes, MQL5 Programming for Traders provides a '
                          'complete free textbook and language reference teaching algorithmic strategy '
                          'coding, custom indicators, order management, and MetaTrader 5 automation.',
  'features': 'Official free algorithmic trading textbook\n'
              'Complete MQL5 syntax & Expert Advisor examples\n'
              'Integrated MetaTrader 5 reference docs\n'
              'Covers indicators, backtesting & event handling\n'
              'Free online web reader with code samples',
  'important_notice': 'Test all automated trading code thoroughly on a demo account before running live.',
  'logo': 'mql5-book.svg',
  'official_website': 'https://www.mql5.com/en/book',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 84,
  'downloads': {'Web': 'https://www.mql5.com/en/book', 'Windows': 'https://www.mql5.com/en/docs'},
  'is_broker': False,
  'api_available': True,
  'api_docs_url': 'https://www.mql5.com/en/docs',
  'algo_support': True,
  'beginner_friendly': False,
  'open_source': False,
  'supported_markets': 'Global Multi-Asset (MetaTrader 5)',
  'trading_segments': 'Algorithmic Strategy Development',
  'charting_features': 'Code examples for custom MT5 indicators & objects',
  'technical_indicators': 'Teaches programming custom indicators & EAs',
  'advantages': 'Official free online textbook published by MetaQuotes\n'
                'Hands-on MQL5 code samples for bots and indicators\n'
                'Linked directly to MQL5 reference documentation',
  'limitations': 'Specific to MetaTrader 5 / MQL5 language\nAssumes willingness to learn C-like programming',
  'customer_support': 'MQL5 developer forum',
  'official_source_url': 'https://www.mql5.com/en/book',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'OpenStax Principles of Finance',
  'publisher': 'Rice University (OpenStax)',
  'pricing_model': 'Free',
  'region': 'Global',
  'category_slug': 'trading-learning-and-books',
  'extra_categories': [],
  'description': 'Free peer-reviewed open-license textbook (web reader & official PDF download) on '
                 'valuation, markets, and portfolio risk.',
  'detailed_description': "Published by Rice University's OpenStax under a Creative Commons license, "
                          'Principles of Finance is a complete college-grade finance textbook available '
                          'completely free online or as a downloadable official PDF covering time value of '
                          'money, stocks, bonds, and financial statement analysis.',
  'features': 'Free official PDF download & web reader\n'
              'Peer-reviewed university finance textbook\n'
              'Covers stock valuation, bonds & risk/return\n'
              'Includes practice problems & worked examples\n'
              'Open Creative Commons CC-BY license',
  'important_notice': 'Official open-educational textbook hosted directly by OpenStax (Rice University).',
  'logo': 'openstax-finance.svg',
  'official_website': 'https://openstax.org/details/books/principles-finance',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 82,
  'downloads': {'Web': 'https://openstax.org/details/books/principles-finance'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': False,
  'beginner_friendly': True,
  'open_source': True,
  'supported_markets': 'Global Finance Principles',
  'trading_segments': 'Valuation, Capital Markets & Portfolio Theory',
  'charting_features': 'Textbook charts, tables & worked calculations',
  'technical_indicators': 'Financial ratios, DCF, bond pricing & CAPM',
  'advantages': 'Free peer-reviewed college finance textbook\n'
                'Official downloadable PDF and online web reader\n'
                'Open Creative Commons (CC-BY) license',
  'limitations': 'Academic finance textbook rather than short-term day-trading guide\nEnglish edition',
  'customer_support': 'OpenStax academic help portal',
  'official_source_url': 'https://openstax.org/details/books/principles-finance',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'SEBI Investor Education Portal',
  'publisher': 'Securities and Exchange Board of India',
  'pricing_model': 'Free',
  'region': 'India',
  'category_slug': 'trading-learning-and-books',
  'extra_categories': [],
  'description': 'Official free Indian securities market booklets, investor awareness documents, and '
                 'regulatory guides by SEBI.',
  'detailed_description': 'The Securities and Exchange Board of India (SEBI) Investor Portal publishes free '
                          'official reading materials, financial planning booklets, primary/secondary market '
                          'guides, and investor protection circulars.',
  'features': 'Official regulatory investor booklets & PDFs\n'
              'Covers equity, derivatives & mutual fund rules\n'
              'Financial planning & risk awareness calculators\n'
              'Grievance redressal (SCORES) information\n'
              'Free public educational portal',
  'important_notice': 'Official Government/Regulatory educational portal for Indian securities markets.',
  'logo': 'sebi-investor.svg',
  'official_website': 'https://investor.sebi.gov.in/',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 85,
  'downloads': {'Web': 'https://investor.sebi.gov.in/'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': False,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'India Securities Markets',
  'trading_segments': 'Regulatory Rules, Investor Rights & Market Basics',
  'charting_features': 'Educational booklets & financial calculators',
  'technical_indicators': 'Risk & regulatory awareness',
  'advantages': "Official source published directly by India's market regulator (SEBI)\n"
                'Free booklets on equity, derivatives, IPOs & mutual funds\n'
                'Links to investor grievance portal (SCORES)',
  'limitations': 'Focuses on Indian market rules and investor protection\nNot a technical charting course',
  'customer_support': 'SEBI investor helpline & portal',
  'official_source_url': 'https://investor.sebi.gov.in/',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'SEC Investor.gov Guides',
  'publisher': 'U.S. Securities and Exchange Commission',
  'pricing_model': 'Free',
  'region': 'US & Global',
  'category_slug': 'trading-learning-and-books',
  'extra_categories': [],
  'description': 'Official U.S. SEC free educational publications, investor bulletins, and market basics '
                 'documents.',
  'detailed_description': "Operated by the U.S. Securities and Exchange Commission's Office of Investor "
                          'Education and Advocacy, Investor.gov offers free official investor bulletins, '
                          'compound interest tools, margin/options risk documents, and fraud prevention '
                          'guides.',
  'features': 'Free U.S. SEC investor bulletins & guides\n'
              'Margin, ETF & options risk educational docs\n'
              'BrokerCheck & adviser verification links\n'
              'Compound interest & financial calculators\n'
              '100% free public domain resources',
  'important_notice': 'Official U.S. Securities and Exchange Commission investor education portal.',
  'logo': 'investor-gov.svg',
  'official_website': 'https://www.investor.gov/',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 81,
  'downloads': {'Web': 'https://www.investor.gov/'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': False,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'US Securities Markets',
  'trading_segments': 'Investor Bulletins, Margin/Options Risk & Tools',
  'charting_features': 'Compound interest & fee calculators',
  'technical_indicators': 'Risk, diversification & fee analysis',
  'advantages': 'Official U.S. SEC public-domain investor guides\n'
                'Unbiased warnings on margin, leverage, and scams\n'
                'Free adviser/broker background check links',
  'limitations': 'U.S. regulatory framework focus\n'
                 'Foundational investor education rather than active trading tactics',
  'customer_support': 'SEC Office of Investor Education',
  'official_source_url': 'https://www.investor.gov/',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Options Industry Council (OIC)',
  'publisher': 'Options Clearing Corporation',
  'pricing_model': 'Free',
  'region': 'US & Global',
  'category_slug': 'trading-learning-and-books',
  'extra_categories': ['options-trading'],
  'description': 'Free official options trading courses, strategy reference guides, and OCC educational '
                 'documents.',
  'detailed_description': 'Sponsored by the Options Clearing Corporation (OCC), OIC provides free structured '
                          'options education covering calls, puts, spreads, Greeks, implied volatility, and '
                          'risk management through articles, webinars, and downloadable guides.',
  'features': 'Official OCC-backed options curriculum\n'
              'Strategy guides (spreads, straddles, collars)\n'
              'Greeks, implied volatility & assignment docs\n'
              'Free webinars, podcasts & study tools\n'
              'No broker upsell or paid subscription',
  'important_notice': 'Options carry significant risk; read Characteristics and Risks of Standardized '
                      'Options before trading.',
  'logo': 'oic-options.svg',
  'official_website': 'https://www.optionseducation.org/',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 83,
  'downloads': {'Web': 'https://www.optionseducation.org/'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': False,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'US Listed Options',
  'trading_segments': 'Options Education, Greeks & Strategies',
  'charting_features': 'Strategy payoff diagrams & study guides',
  'technical_indicators': 'Options Greeks, IV & assignment mechanics',
  'advantages': 'Backed by the Options Clearing Corporation (OCC)\n'
                '100% free structured beginner-to-advanced options courses\n'
                'No broker sales pitch',
  'limitations': 'Uses US equity/index options conventions\nEducational portal only',
  'customer_support': 'OIC Investor Services',
  'official_source_url': 'https://www.optionseducation.org/',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Khan Academy Finance & Markets',
  'publisher': 'Khan Academy',
  'pricing_model': 'Free',
  'region': 'Global',
  'category_slug': 'trading-learning-and-books',
  'extra_categories': [],
  'description': 'Free interactive video courses explaining stocks, bonds, options, futures, and financial '
                 'statements.',
  'detailed_description': "Khan Academy's Finance and Capital Markets curriculum teaches foundational market "
                          'mechanics—covering interest, inflation, stocks, short selling, bonds, '
                          'derivatives, and banking—through clear, self-paced video lessons.',
  'features': 'Free video lessons & practice exercises\n'
              'Covers stocks, bonds, options & futures\n'
              'Financial statement & accounting basics\n'
              'Beginner-friendly visual explanations\n'
              'Completely free non-profit platform',
  'important_notice': 'Educational lessons designed for conceptual mastery of financial markets.',
  'logo': 'khan-finance.svg',
  'official_website': 'https://www.khanacademy.org/economics-finance-domain/core-finance',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 86,
  'downloads': {'Web': 'https://www.khanacademy.org/economics-finance-domain/core-finance'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': False,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'Global Financial Concepts',
  'trading_segments': 'Stocks, Bonds, Options, Futures & Macro',
  'charting_features': 'Whiteboard video lessons',
  'technical_indicators': 'Market mechanics & valuation fundamentals',
  'advantages': 'Completely free non-profit video curriculum\n'
                'Clear visual explanations of complex derivatives\n'
                'Self-paced with zero ads',
  'limitations': 'Conceptual foundation rather than live platform tutorials\nWeb-based curriculum',
  'customer_support': 'Khan Academy help center',
  'official_source_url': 'https://www.khanacademy.org/economics-finance-domain/core-finance',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'Investopedia Trading Guides',
  'publisher': 'Investopedia (Dotdash Meredith)',
  'pricing_model': 'Free',
  'region': 'Global',
  'category_slug': 'trading-learning-and-books',
  'extra_categories': ['trading-analysis-tools'],
  'description': 'Free financial encyclopedia, technical indicator tutorials, and trading strategy reference '
                 'guides.',
  'detailed_description': 'Investopedia offers thousands of peer-reviewed reference articles explaining '
                          'chart patterns, technical indicators, fundamental ratios, order types, and risk '
                          'management frameworks used by global traders.',
  'features': 'Comprehensive financial & trading dictionary\n'
              'Technical analysis & indicator tutorials\n'
              'Fundamental ratio & valuation guides\n'
              'Broker & platform educational comparisons\n'
              'Free web-accessible reference library',
  'important_notice': 'Reference content is informational only; verify broker terms directly with providers.',
  'logo': 'investopedia.svg',
  'official_website': 'https://www.investopedia.com/',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 90,
  'downloads': {'Web': 'https://www.investopedia.com/'},
  'is_broker': False,
  'api_available': False,
  'api_docs_url': None,
  'algo_support': False,
  'beginner_friendly': True,
  'open_source': False,
  'supported_markets': 'Global Markets',
  'trading_segments': 'Trading Terms, Indicators & Strategy Guides',
  'charting_features': 'Annotated chart pattern & indicator articles',
  'technical_indicators': 'Explains RSI, MACD, Bollinger Bands & fundamentals',
  'advantages': 'Huge searchable glossary of trading terms and indicators\n'
                'Clear step-by-step indicator formulas and examples\n'
                'Free web reference library',
  'limitations': 'Ad-supported web pages\nGeneral reference rather than structured textbook order',
  'customer_support': 'Editorial contact form',
  'official_source_url': 'https://www.investopedia.com/',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None},
 {'app_name': 'QuantInsti Quantitative Blog',
  'publisher': 'QuantInsti Quantitative Learning',
  'pricing_model': 'Free',
  'region': 'Global',
  'category_slug': 'trading-learning-and-books',
  'extra_categories': ['algorithmic-trading'],
  'description': 'Free quantitative trading tutorials, Python backtesting articles, and strategy research '
                 'documents.',
  'detailed_description': "QuantInsti's official editorial blog publishes free in-depth tutorials on Python "
                          'for trading, statistical arbitrage, machine learning in finance, risk metrics, '
                          'and downloadable quant code walkthroughs.',
  'features': 'Free Python & quant trading tutorials\n'
              'Backtesting, Sharpe ratio & risk guides\n'
              'Statistical arbitrage & momentum studies\n'
              'Downloadable notebook & formula walkthroughs\n'
              'Regularly updated research articles',
  'important_notice': 'Educational tutorials for quantitative strategy research; verify assumptions before '
                      'live trading.',
  'logo': 'quantinsti.svg',
  'official_website': 'https://blog.quantinsti.com/',
  'featured': False,
  'verification_status': 'pending',
  'popularity_score': 82,
  'downloads': {'Web': 'https://blog.quantinsti.com/'},
  'is_broker': False,
  'api_available': True,
  'api_docs_url': None,
  'algo_support': True,
  'beginner_friendly': False,
  'open_source': False,
  'supported_markets': 'Global Quant & Algorithmic Trading',
  'trading_segments': 'Python Backtesting, Risk Metrics & Quant Research',
  'charting_features': 'Python matplotlib/Plotly backtest visualizations',
  'technical_indicators': 'Sharpe ratio, statistical arbitrage & ML signals',
  'advantages': 'Practical free Python tutorials for quantitative trading\n'
                'Explains backtesting pitfalls, slippage, and risk metrics\n'
                'Downloadable code snippets in tutorials',
  'limitations': 'Promotes paid EPAT/Quantra courses alongside free blog articles\n'
                 'Requires Python familiarity',
  'customer_support': 'Editorial portal',
  'official_source_url': 'https://blog.quantinsti.com/',
  'brokerage_charges': None,
  'account_opening_charges': None,
  'amc_charges': None,
  'regulatory_info': None,
  'verification_notes': 'Initial catalog listing; awaiting admin verification.',
  'last_checked_at': None,
  'fee_source_url': None,
  'regulatory_source_url': None}]
