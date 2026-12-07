# GTI.i_cols_filter()

Let readers filter the table by its columns.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/gti.py#L964-L1109)

``` python
GTI.i_cols_filter(
    columns=None,
    type="auto",
)
```

A search looks for text anywhere in a row; filters let readers narrow the table by what's in a column: a range of numbers or dates, a choice of its values, or text in it alone. Together, they can keep the rows a question is about (the single-tier municipalities of over 10,000 people, say).

A filtered column has a filter button in its label, which opens the column's filter. Its rows are filtered by the text they show (`"text"`: those with a cell containing what's typed, ignoring case and accents, as the search does), by a choice of the column's values (`"facet"`: a checklist of them, each with the number of rows that have it, given the other filters and the search), by a range of its numbers (`"range"`: at least one value, and at most another), by a range of its dates (`"date"`: from one date, to another, picked in date fields, or date and time fields for a column with times), or by one of its booleans (`"bool"`: any value, true, false, or missing, with the number of rows that have each, and their text as the table shows it). The facets, ranges, date ranges and booleans go by the column's values, not by how they're formatted. Rows are shown when they pass every filter, and the search; the info panel (from the (i) button in the control bar) says how many filters there are, and can clear them. The bar also shows the filters that are on, and its `{ }` button opens them as text, a query as [`i_view()`](../reference/GTI.i_view.md#great_tables.GTI.i_view) takes it, which readers can edit (with suggestions as they type, and a column's label in place of its name, which is put there for it). Filters are off by default.

Each call sets the filters of the columns it's given, so that some columns can be filtered one way, and others another; a later call for a column replaces what an earlier one set.

The [*Filtering the Rows*](../user-guide/gti-tables.md#filtering-the-rows) section of the **User Guide** has more examples, and the query that the filters can be written as.

## Parameters

`columns: SelectExpr = None`  
The columns to filter by: a column name, a list of them, or a selector (e.g., Polars' `cs.numeric()`). With `None` (the default), every column but the stub (which can be named). The row group column can't be filtered.

`type: FilterType | None = "auto"`  
How the columns are filtered: `"text"`, `"facet"`, `"range"` (for columns of numbers), `"date"` (for columns of dates, or dates and times without a time zone), or `"bool"` (for columns of booleans), or `"auto"` to choose by the column: a range for numbers, a date range for dates, a bool filter for booleans, a facet for categories (and text columns with only a few values, each repeated), and text otherwise. With `None`, the columns aren't filtered.

## Returns

`GTI`  
The GTI object is returned.

## Examples

Here's a table of Ontario's municipalities that can be filtered by status (a facet, as there are only a few of them) and population (a range).

``` python
from great_tables import GTI
from great_tables.data import towny

(
    GTI(towny[["name", "status", "population_2021"]], rowname_col="name")
    .fmt_integer(columns="population_2021")
    .i_cols_filter(columns=["status", "population_2021"])
)
```

|  | status | population_2021 |
|----|----|----|
| Addington Highlands | lower-tier | 2,534 |
| Adelaide Metcalfe | lower-tier | 3,011 |
| Adjala-Tosorontio | lower-tier | 10,989 |
| Admaston/Bromley | lower-tier | 2,995 |
| Ajax | lower-tier | 126,666 |
| Alberton | single-tier | 954 |
| Alfred and Plantagenet | lower-tier | 9,949 |
| Algonquin Highlands | lower-tier | 2,588 |
| Alnwick/Haldimand | lower-tier | 7,473 |
| Amaranth | lower-tier | 4,327 |
| Amherstburg | lower-tier | 23,524 |
| The Archipelago | single-tier | 979 |
| Armour | single-tier | 1,459 |
| Armstrong | single-tier | 1,199 |
| Arnprior | lower-tier | 9,629 |
| Arran-Elderslie | lower-tier | 6,913 |
| Ashfield-Colborne-Wawanosh | lower-tier | 5,884 |
| Asphodel-Norwood | lower-tier | 4,658 |
| Assiginack | single-tier | 1,008 |
| Athens | lower-tier | 3,042 |
| Atikokan | single-tier | 2,642 |
| Augusta | lower-tier | 7,386 |
| Aurora | lower-tier | 62,057 |
| Aylmer | lower-tier | 7,699 |
| Baldwin | single-tier | 579 |
| Bancroft | lower-tier | 4,065 |
| Barrie | single-tier | 147,829 |
| Bayham | lower-tier | 7,096 |
| Beckwith | lower-tier | 9,021 |
| Belleville | single-tier | 55,071 |
| Billings | single-tier | 753 |
| Black River-Matheson | single-tier | 2,572 |
| Blandford-Blenheim | lower-tier | 7,565 |
| Blind River | single-tier | 3,422 |
| The Blue Mountains | lower-tier | 9,390 |
| Bluewater | lower-tier | 7,540 |
| Bonfield | single-tier | 2,146 |
| Bonnechere Valley | lower-tier | 3,898 |
| Bracebridge | lower-tier | 17,305 |
| Bradford West Gwillimbury | lower-tier | 42,880 |
| Brampton | lower-tier | 656,480 |
| Brant | single-tier | 39,474 |
| Brantford | single-tier | 104,688 |
| Brethour | single-tier | 105 |
| Brighton | lower-tier | 12,108 |
| Brock | lower-tier | 12,567 |
| Brockton | lower-tier | 9,784 |
| Brockville | single-tier | 22,116 |
| Brooke-Alvinston | lower-tier | 2,359 |
| Bruce Mines | single-tier | 582 |
| Brudenell, Lyndoch and Raglan | lower-tier | 1,552 |
| Burk's Falls | single-tier | 957 |
| Burlington | lower-tier | 186,948 |
| Burpee and Mills | single-tier | 382 |
| Caledon | lower-tier | 76,581 |
| Callander | single-tier | 3,964 |
| Calvin | single-tier | 557 |
| Cambridge | lower-tier | 138,479 |
| Carleton Place | lower-tier | 12,517 |
| Carling | single-tier | 1,491 |
| Carlow/Mayo | lower-tier | 953 |
| Casey | single-tier | 341 |
| Casselman | lower-tier | 3,960 |
| Cavan Monaghan | lower-tier | 10,016 |
| Central Elgin | lower-tier | 13,746 |
| Central Frontenac | lower-tier | 4,892 |
| Central Huron | lower-tier | 7,799 |
| Central Manitoulin | single-tier | 2,235 |
| Centre Hastings | lower-tier | 4,801 |
| Centre Wellington | lower-tier | 31,093 |
| Chamberlain | single-tier | 311 |
| Champlain | lower-tier | 8,665 |
| Chapleau | single-tier | 1,942 |
| Chapple | single-tier | 763 |
| Charlton and Dack | single-tier | 686 |
| Chatham-Kent | single-tier | 103,988 |
| Chatsworth | lower-tier | 7,080 |
| Chisholm | single-tier | 1,312 |
| Clarence-Rockland | lower-tier | 26,505 |
| Clarington | lower-tier | 101,427 |
| Clearview | lower-tier | 14,814 |
| Cobalt | single-tier | 989 |
| Cobourg | lower-tier | 20,519 |
| Cochrane | single-tier | 5,390 |
| Cockburn Island | single-tier | 16 |
| Coleman | single-tier | 517 |
| Collingwood | lower-tier | 24,811 |
| Conmee | single-tier | 798 |
| Cornwall | single-tier | 47,845 |
| Cramahe | lower-tier | 6,509 |
| Dawn-Euphemia | lower-tier | 1,968 |
| Dawson | single-tier | 399 |
| Deep River | lower-tier | 4,175 |
| Deseronto | lower-tier | 1,747 |
| Dorion | single-tier | 375 |
| Douro-Dummer | lower-tier | 7,632 |
| Drummond/North Elmsley | lower-tier | 8,183 |
| Dryden | single-tier | 7,388 |
| Dubreuilville | single-tier | 576 |
| Dutton/Dunwich | lower-tier | 4,152 |
| Dysart, Dudley, Harcourt, Guilford, Harburn, Bruton, Havelock, Eyre and Clyde | lower-tier | 7,182 |
| Ear Falls | single-tier | 924 |
| East Ferris | single-tier | 4,946 |
| East Garafraxa | lower-tier | 2,794 |
| East Gwillimbury | lower-tier | 34,637 |
| East Hawkesbury | lower-tier | 3,418 |
| East Zorra-Tavistock | lower-tier | 7,841 |
| Edwardsburgh/Cardinal | lower-tier | 7,505 |
| Elizabethtown-Kitley | lower-tier | 9,545 |
| Elliot Lake | single-tier | 11,372 |
| Emo | single-tier | 1,204 |
| Englehart | single-tier | 1,442 |
| Enniskillen | lower-tier | 2,825 |
| Erin | lower-tier | 11,981 |
| Espanola | single-tier | 5,185 |
| Essa | lower-tier | 22,970 |
| Essex | lower-tier | 21,216 |
| Evanturel | single-tier | 502 |
| Faraday | lower-tier | 1,612 |
| Fauquier-Strickland | single-tier | 467 |
| Fort Erie | lower-tier | 32,901 |
| Fort Frances | single-tier | 7,466 |
| French River | single-tier | 2,828 |
| Front of Yonge | lower-tier | 2,595 |
| Frontenac Islands | lower-tier | 1,930 |
| Gananoque | single-tier | 5,383 |
| Gauthier | single-tier | 151 |
| Georgian Bay | lower-tier | 3,441 |
| Georgian Bluffs | lower-tier | 11,100 |
| Georgina | lower-tier | 47,642 |
| Gillies | single-tier | 441 |
| Goderich | lower-tier | 7,881 |
| Gordon/Barrie Island | single-tier | 613 |
| Gore Bay | single-tier | 808 |
| Grand Valley | lower-tier | 3,851 |
| Gravenhurst | lower-tier | 13,157 |
| Greater Madawaska | lower-tier | 2,864 |
| Greater Napanee | lower-tier | 16,879 |
| Greater Sudbury | single-tier | 166,004 |
| Greenstone | single-tier | 4,309 |
| Grey Highlands | lower-tier | 10,424 |
| Grimsby | lower-tier | 28,883 |
| Guelph | single-tier | 143,740 |
| Guelph/Eramosa | lower-tier | 13,904 |
| Haldimand | single-tier | 49,216 |
| Halton Hills | lower-tier | 62,951 |
| Hamilton | lower-tier | 11,059 |
| Hamilton | single-tier | 569,353 |
| Hanover | lower-tier | 7,967 |
| Harley | single-tier | 524 |
| Harris | single-tier | 530 |
| Hastings Highlands | lower-tier | 4,385 |
| Havelock-Belmont-Methuen | lower-tier | 5,083 |
| Hawkesbury | lower-tier | 10,194 |
| Head, Clara and Maria | lower-tier | 267 |
| Hearst | single-tier | 4,794 |
| Highlands East | lower-tier | 3,830 |
| Hilliard | single-tier | 215 |
| Hilton | single-tier | 382 |
| Hilton Beach | single-tier | 198 |
| Hornepayne | single-tier | 968 |
| Horton | lower-tier | 3,182 |
| Howick | lower-tier | 4,045 |
| Hudson | single-tier | 530 |
| Huntsville | lower-tier | 21,147 |
| Huron East | lower-tier | 9,512 |
| Huron Shores | single-tier | 1,860 |
| Huron-Kinloss | lower-tier | 7,723 |
| Ignace | single-tier | 1,206 |
| Ingersoll | lower-tier | 13,693 |
| Innisfil | lower-tier | 43,326 |
| Iroquois Falls | single-tier | 4,418 |
| James | single-tier | 348 |
| Jocelyn | single-tier | 314 |
| Johnson | single-tier | 749 |
| Joly | single-tier | 293 |
| Kapuskasing | single-tier | 8,057 |
| Kawartha Lakes | single-tier | 79,247 |
| Kearney | single-tier | 974 |
| Kenora | single-tier | 14,967 |
| Kerns | single-tier | 330 |
| Killaloe, Hagarty and Richards | lower-tier | 2,410 |
| Killarney | single-tier | 397 |
| Kincardine | lower-tier | 12,268 |
| King | lower-tier | 27,333 |
| Kingston | single-tier | 132,485 |
| Kingsville | lower-tier | 22,119 |
| Kirkland Lake | single-tier | 7,750 |
| Kitchener | lower-tier | 256,885 |
| La Vallee | single-tier | 788 |
| Laird | single-tier | 1,121 |
| Lake of Bays | lower-tier | 3,759 |
| Lake of the Woods | single-tier | 308 |
| Lakeshore | lower-tier | 40,410 |
| Lambton Shores | lower-tier | 11,876 |
| Lanark Highlands | lower-tier | 5,737 |
| Larder Lake | single-tier | 745 |
| LaSalle | lower-tier | 32,721 |
| Latchford | single-tier | 355 |
| Laurentian Hills | lower-tier | 2,885 |
| Laurentian Valley | lower-tier | 9,450 |
| Leamington | lower-tier | 29,680 |
| Leeds and the Thousand Islands | lower-tier | 9,804 |
| Limerick | lower-tier | 436 |
| Lincoln | lower-tier | 25,719 |
| London | single-tier | 422,324 |
| Loyalist | lower-tier | 17,943 |
| Lucan Biddulph | lower-tier | 5,680 |
| Macdonald, Meredith and Aberdeen Additional | single-tier | 1,513 |
| Machar | single-tier | 969 |
| Machin | single-tier | 1,012 |
| Madawaska Valley | lower-tier | 3,927 |
| Madoc | lower-tier | 2,233 |
| Magnetawan | single-tier | 1,753 |
| Malahide | lower-tier | 9,308 |
| Manitouwadge | single-tier | 1,974 |
| Mapleton | lower-tier | 10,839 |
| Marathon | single-tier | 3,138 |
| Markham | lower-tier | 338,503 |
| Markstay-Warren | single-tier | 2,708 |
| Marmora and Lake | lower-tier | 4,267 |
| Matachewan | single-tier | 268 |
| Mattawa | single-tier | 1,881 |
| Mattawan | single-tier | 153 |
| Mattice-Val Côté | single-tier | 542 |
| McDougall | single-tier | 2,744 |
| McGarry | single-tier | 579 |
| McKellar | single-tier | 1,419 |
| McMurrich/Monteith | single-tier | 907 |
| McNab/Braeside | lower-tier | 7,591 |
| Meaford | lower-tier | 11,485 |
| Melancthon | lower-tier | 3,132 |
| Merrickville-Wolford | lower-tier | 3,135 |
| Middlesex Centre | lower-tier | 18,928 |
| Midland | lower-tier | 17,817 |
| Milton | lower-tier | 132,979 |
| Minden Hills | lower-tier | 6,971 |
| Minto | lower-tier | 9,094 |
| Mississauga | lower-tier | 717,961 |
| Mississippi Mills | lower-tier | 14,740 |
| Mono | lower-tier | 9,421 |
| Montague | lower-tier | 3,914 |
| Moonbeam | single-tier | 1,157 |
| Moosonee | single-tier | 1,512 |
| Morley | single-tier | 493 |
| Morris-Turnberry | lower-tier | 3,590 |
| Mulmur | lower-tier | 3,571 |
| Muskoka Lakes | lower-tier | 7,652 |
| Nairn and Hyman | single-tier | 373 |
| The Nation | lower-tier | 13,350 |
| Neebing | single-tier | 2,241 |
| New Tecumseth | lower-tier | 43,948 |
| Newbury | lower-tier | 440 |
| Newmarket | lower-tier | 87,942 |
| Niagara Falls | lower-tier | 94,415 |
| Niagara-on-the-Lake | lower-tier | 19,088 |
| Nipigon | single-tier | 1,473 |
| Nipissing | single-tier | 1,769 |
| Norfolk | single-tier | 67,490 |
| North Algona Wilberforce | lower-tier | 3,111 |
| North Bay | single-tier | 52,662 |
| North Dumfries | lower-tier | 10,619 |
| North Dundas | lower-tier | 11,304 |
| North Frontenac | lower-tier | 2,285 |
| North Glengarry | lower-tier | 10,144 |
| North Grenville | lower-tier | 17,964 |
| North Huron | lower-tier | 5,052 |
| North Kawartha | lower-tier | 2,877 |
| North Middlesex | lower-tier | 6,307 |
| North Perth | lower-tier | 15,538 |
| The North Shore | single-tier | 531 |
| North Stormont | lower-tier | 7,400 |
| Northeastern Manitoulin and the Islands | single-tier | 2,641 |
| Northern Bruce Peninsula | lower-tier | 4,404 |
| Norwich | lower-tier | 11,151 |
| Oakville | lower-tier | 213,759 |
| O'Connor | single-tier | 689 |
| Oil Springs | lower-tier | 647 |
| Oliver Paipoonge | single-tier | 6,035 |
| Opasatika | single-tier | 200 |
| Orangeville | lower-tier | 30,167 |
| Orillia | single-tier | 33,411 |
| Oro-Medonte | lower-tier | 23,017 |
| Oshawa | lower-tier | 175,383 |
| Otonabee-South Monaghan | lower-tier | 7,087 |
| Ottawa | single-tier | 1,017,449 |
| Owen Sound | lower-tier | 21,612 |
| Papineau-Cameron | single-tier | 982 |
| Parry Sound | single-tier | 6,879 |
| Pelee | single-tier | 230 |
| Pelham | lower-tier | 18,192 |
| Pembroke | single-tier | 14,364 |
| Penetanguishene | lower-tier | 10,077 |
| Perry | single-tier | 2,650 |
| Perth | lower-tier | 6,469 |
| Perth East | lower-tier | 12,595 |
| Perth South | lower-tier | 3,776 |
| Petawawa | lower-tier | 18,160 |
| Peterborough | single-tier | 83,651 |
| Petrolia | lower-tier | 6,013 |
| Pickering | lower-tier | 99,186 |
| Pickle Lake | single-tier | 398 |
| Plummer Additional | single-tier | 757 |
| Plympton-Wyoming | lower-tier | 8,308 |
| Point Edward | lower-tier | 1,930 |
| Port Colborne | lower-tier | 20,033 |
| Port Hope | lower-tier | 17,294 |
| Powassan | single-tier | 3,346 |
| Prescott | single-tier | 4,078 |
| Prince | single-tier | 975 |
| Prince Edward | single-tier | 25,704 |
| Puslinch | lower-tier | 7,944 |
| Quinte West | single-tier | 46,560 |
| Rainy River | single-tier | 752 |
| Ramara | lower-tier | 10,377 |
| Red Lake | single-tier | 4,094 |
| Red Rock | single-tier | 895 |
| Renfrew | lower-tier | 8,190 |
| Richmond Hill | lower-tier | 202,022 |
| Rideau Lakes | lower-tier | 10,883 |
| Russell | lower-tier | 19,598 |
| Ryerson | single-tier | 745 |
| Sables-Spanish Rivers | single-tier | 3,237 |
| Sarnia | lower-tier | 72,047 |
| Saugeen Shores | lower-tier | 15,908 |
| Sault Ste. Marie | single-tier | 72,051 |
| Schreiber | single-tier | 1,039 |
| Scugog | lower-tier | 21,581 |
| Seguin | single-tier | 5,280 |
| Selwyn | lower-tier | 18,653 |
| Severn | lower-tier | 14,576 |
| Shelburne | lower-tier | 8,994 |
| Shuniah | single-tier | 3,247 |
| Sioux Lookout | single-tier | 5,839 |
| Sioux Narrows-Nestor Falls | single-tier | 727 |
| Smiths Falls | single-tier | 9,254 |
| Smooth Rock Falls | single-tier | 1,200 |
| South Algonquin | single-tier | 1,055 |
| South Bruce | lower-tier | 5,880 |
| South Bruce Peninsula | lower-tier | 9,137 |
| South Dundas | lower-tier | 11,044 |
| South Frontenac | lower-tier | 20,188 |
| South Glengarry | lower-tier | 13,330 |
| South Huron | lower-tier | 10,063 |
| South River | single-tier | 1,101 |
| South Stormont | lower-tier | 13,570 |
| Southgate | lower-tier | 8,716 |
| Southwest Middlesex | lower-tier | 5,893 |
| South-West Oxford | lower-tier | 7,583 |
| Southwold | lower-tier | 4,851 |
| Spanish | single-tier | 670 |
| Springwater | lower-tier | 21,701 |
| St. Catharines | lower-tier | 136,803 |
| St. Clair | lower-tier | 14,659 |
| St. Joseph | single-tier | 1,426 |
| St. Marys | single-tier | 7,386 |
| St. Thomas | single-tier | 42,840 |
| St.-Charles | single-tier | 1,357 |
| Stirling-Rawdon | lower-tier | 5,015 |
| Stone Mills | lower-tier | 7,826 |
| Stratford | single-tier | 33,232 |
| Strathroy-Caradoc | lower-tier | 23,871 |
| Strong | single-tier | 1,566 |
| Sundridge | single-tier | 938 |
| Tarbutt | single-tier | 573 |
| Tay | lower-tier | 11,091 |
| Tay Valley | lower-tier | 5,925 |
| Tecumseh | lower-tier | 23,300 |
| Tehkummah | single-tier | 450 |
| Temagami | single-tier | 862 |
| Temiskaming Shores | single-tier | 9,634 |
| Terrace Bay | single-tier | 1,528 |
| Thames Centre | lower-tier | 13,980 |
| Thessalon | single-tier | 1,260 |
| Thornloe | single-tier | 92 |
| Thorold | lower-tier | 23,816 |
| Thunder Bay | single-tier | 108,843 |
| Tillsonburg | lower-tier | 18,615 |
| Timmins | single-tier | 41,145 |
| Tiny | lower-tier | 12,966 |
| Toronto | single-tier | 2,794,356 |
| Trent Hills | lower-tier | 13,861 |
| Trent Lakes | lower-tier | 6,439 |
| Tudor and Cashel | lower-tier | 740 |
| Tweed | lower-tier | 6,067 |
| Tyendinaga | lower-tier | 4,538 |
| Uxbridge | lower-tier | 21,556 |
| Val Rita-Harty | single-tier | 757 |
| Vaughan | lower-tier | 323,103 |
| Wainfleet | lower-tier | 6,887 |
| Warwick | lower-tier | 3,641 |
| Wasaga Beach | lower-tier | 24,862 |
| Waterloo | lower-tier | 121,436 |
| Wawa | single-tier | 2,705 |
| Welland | lower-tier | 55,750 |
| Wellesley | lower-tier | 11,318 |
| Wellington North | lower-tier | 12,431 |
| West Elgin | lower-tier | 5,060 |
| West Grey | lower-tier | 13,131 |
| West Lincoln | lower-tier | 15,454 |
| West Nipissing | single-tier | 14,583 |
| West Perth | lower-tier | 9,038 |
| Westport | lower-tier | 634 |
| Whitby | lower-tier | 138,501 |
| Whitchurch-Stouffville | lower-tier | 49,864 |
| White River | single-tier | 557 |
| Whitestone | single-tier | 1,075 |
| Whitewater | lower-tier | 7,225 |
| Wilmot | lower-tier | 21,429 |
| Windsor | single-tier | 229,660 |
| Wollaston | lower-tier | 721 |
| Woodstock | lower-tier | 46,705 |
| Woolwich | lower-tier | 26,999 |
| Zorra | lower-tier | 8,628 |

A column of dates (here, made from the dataset's text) is filtered by a date range, from one date to another.

``` python
import pandas as pd
from great_tables.data import sp500

sp500_2025 = sp500[sp500["date"] >= "2025-01-01"].assign(
    date=lambda df: pd.to_datetime(df["date"])
)

(
    GTI(sp500_2025[["date", "open", "close"]])
    .fmt_date(columns="date", date_style="month_day_year")
    .fmt_currency(columns=["open", "close"])
    .i_cols_filter(columns="date")
)
```

| date               | open       | close      |
|--------------------|------------|------------|
| December 31, 2025  | \$6,898.82 | \$6,845.50 |
| December 30, 2025  | \$6,900.44 | \$6,896.24 |
| December 29, 2025  | \$6,903.60 | \$6,905.74 |
| December 26, 2025  | \$6,936.02 | \$6,929.94 |
| December 24, 2025  | \$6,904.91 | \$6,932.05 |
| December 23, 2025  | \$6,872.41 | \$6,909.79 |
| December 22, 2025  | \$6,865.21 | \$6,878.49 |
| December 19, 2025  | \$6,792.62 | \$6,834.50 |
| December 18, 2025  | \$6,778.06 | \$6,774.76 |
| December 17, 2025  | \$6,802.88 | \$6,721.43 |
| December 16, 2025  | \$6,800.12 | \$6,800.26 |
| December 15, 2025  | \$6,860.19 | \$6,816.51 |
| December 12, 2025  | \$6,886.85 | \$6,827.41 |
| December 11, 2025  | \$6,861.30 | \$6,901.00 |
| December 10, 2025  | \$6,833.49 | \$6,886.68 |
| December 9, 2025   | \$6,840.61 | \$6,840.51 |
| December 8, 2025   | \$6,875.20 | \$6,846.51 |
| December 5, 2025   | \$6,866.32 | \$6,870.40 |
| December 4, 2025   | \$6,866.47 | \$6,857.12 |
| December 3, 2025   | \$6,815.29 | \$6,849.72 |
| December 2, 2025   | \$6,830.96 | \$6,829.37 |
| December 1, 2025   | \$6,812.30 | \$6,812.63 |
| November 28, 2025  | \$6,822.52 | \$6,849.09 |
| November 26, 2025  | \$6,793.55 | \$6,812.61 |
| November 25, 2025  | \$6,697.03 | \$6,765.88 |
| November 24, 2025  | \$6,636.54 | \$6,705.12 |
| November 21, 2025  | \$6,555.77 | \$6,602.99 |
| November 20, 2025  | \$6,737.93 | \$6,538.76 |
| November 19, 2025  | \$6,625.84 | \$6,642.16 |
| November 18, 2025  | \$6,641.19 | \$6,617.32 |
| November 17, 2025  | \$6,713.61 | \$6,672.41 |
| November 14, 2025  | \$6,672.14 | \$6,734.11 |
| November 13, 2025  | \$6,826.47 | \$6,737.49 |
| November 12, 2025  | \$6,867.77 | \$6,850.92 |
| November 11, 2025  | \$6,815.64 | \$6,846.61 |
| November 10, 2025  | \$6,785.36 | \$6,832.43 |
| November 7, 2025   | \$6,696.18 | \$6,728.80 |
| November 6, 2025   | \$6,787.59 | \$6,720.32 |
| November 5, 2025   | \$6,769.77 | \$6,796.29 |
| November 4, 2025   | \$6,788.52 | \$6,771.55 |
| November 3, 2025   | \$6,882.32 | \$6,851.97 |
| October 31, 2025   | \$6,879.17 | \$6,840.20 |
| October 30, 2025   | \$6,860.50 | \$6,822.34 |
| October 29, 2025   | \$6,910.95 | \$6,890.59 |
| October 28, 2025   | \$6,897.74 | \$6,890.89 |
| October 27, 2025   | \$6,845.46 | \$6,875.16 |
| October 24, 2025   | \$6,772.07 | \$6,791.69 |
| October 23, 2025   | \$6,703.65 | \$6,738.44 |
| October 22, 2025   | \$6,741.34 | \$6,699.40 |
| October 21, 2025   | \$6,736.75 | \$6,735.35 |
| October 20, 2025   | \$6,690.05 | \$6,735.13 |
| October 17, 2025   | \$6,613.27 | \$6,664.01 |
| October 16, 2025   | \$6,689.02 | \$6,629.07 |
| October 15, 2025   | \$6,688.27 | \$6,671.06 |
| October 14, 2025   | \$6,602.49 | \$6,644.31 |
| October 13, 2025   | \$6,622.53 | \$6,654.72 |
| October 10, 2025   | \$6,740.49 | \$6,552.51 |
| October 9, 2025    | \$6,760.50 | \$6,735.11 |
| October 8, 2025    | \$6,723.87 | \$6,753.72 |
| October 7, 2025    | \$6,746.14 | \$6,714.59 |
| October 6, 2025    | \$6,733.86 | \$6,740.28 |
| October 3, 2025    | \$6,722.14 | \$6,715.79 |
| October 2, 2025    | \$6,731.31 | \$6,715.35 |
| October 1, 2025    | \$6,664.92 | \$6,711.20 |
| September 30, 2025 | \$6,656.19 | \$6,688.46 |
| September 29, 2025 | \$6,661.58 | \$6,661.21 |
| September 26, 2025 | \$6,615.38 | \$6,643.70 |
| September 25, 2025 | \$6,608.19 | \$6,604.72 |
| September 24, 2025 | \$6,669.79 | \$6,637.97 |
| September 23, 2025 | \$6,692.44 | \$6,656.92 |
| September 22, 2025 | \$6,654.28 | \$6,693.75 |
| September 19, 2025 | \$6,647.11 | \$6,664.36 |
| September 18, 2025 | \$6,626.85 | \$6,631.96 |
| September 17, 2025 | \$6,604.87 | \$6,600.35 |
| September 16, 2025 | \$6,624.13 | \$6,606.76 |
| September 15, 2025 | \$6,603.49 | \$6,615.28 |
| September 12, 2025 | \$6,590.66 | \$6,584.29 |
| September 11, 2025 | \$6,554.41 | \$6,587.47 |
| September 10, 2025 | \$6,550.29 | \$6,532.04 |
| September 9, 2025  | \$6,503.33 | \$6,512.61 |
| September 8, 2025  | \$6,498.09 | \$6,495.15 |
| September 5, 2025  | \$6,529.08 | \$6,481.50 |
| September 4, 2025  | \$6,456.60 | \$6,502.08 |
| September 3, 2025  | \$6,445.82 | \$6,448.26 |
| September 2, 2025  | \$6,401.51 | \$6,415.54 |
| August 29, 2025    | \$6,489.28 | \$6,460.26 |
| August 28, 2025    | \$6,483.84 | \$6,501.86 |
| August 27, 2025    | \$6,462.26 | \$6,481.40 |
| August 26, 2025    | \$6,435.49 | \$6,465.94 |
| August 25, 2025    | \$6,457.67 | \$6,439.32 |
| August 22, 2025    | \$6,384.59 | \$6,466.91 |
| August 21, 2025    | \$6,380.83 | \$6,370.17 |
| August 20, 2025    | \$6,406.62 | \$6,395.78 |
| August 19, 2025    | \$6,446.24 | \$6,411.37 |
| August 18, 2025    | \$6,445.02 | \$6,449.15 |
| August 15, 2025    | \$6,477.38 | \$6,449.80 |
| August 14, 2025    | \$6,453.46 | \$6,468.54 |
| August 13, 2025    | \$6,462.67 | \$6,466.58 |
| August 12, 2025    | \$6,395.17 | \$6,445.76 |
| August 11, 2025    | \$6,389.67 | \$6,373.45 |
| August 8, 2025     | \$6,355.22 | \$6,389.45 |
| August 7, 2025     | \$6,374.32 | \$6,340.00 |
| August 6, 2025     | \$6,309.30 | \$6,345.06 |
| August 5, 2025     | \$6,336.63 | \$6,299.19 |
| August 4, 2025     | \$6,271.71 | \$6,329.94 |
| August 1, 2025     | \$6,287.28 | \$6,238.01 |
| July 31, 2025      | \$6,427.02 | \$6,339.39 |
| July 30, 2025      | \$6,381.23 | \$6,362.90 |
| July 29, 2025      | \$6,405.62 | \$6,370.86 |
| July 28, 2025      | \$6,397.69 | \$6,389.77 |
| July 25, 2025      | \$6,370.01 | \$6,388.64 |
| July 24, 2025      | \$6,368.60 | \$6,363.35 |
| July 23, 2025      | \$6,326.90 | \$6,358.91 |
| July 22, 2025      | \$6,306.60 | \$6,309.62 |
| July 21, 2025      | \$6,304.74 | \$6,305.60 |
| July 18, 2025      | \$6,312.95 | \$6,296.79 |
| July 17, 2025      | \$6,263.40 | \$6,297.36 |
| July 16, 2025      | \$6,254.50 | \$6,263.70 |
| July 15, 2025      | \$6,295.29 | \$6,243.76 |
| July 14, 2025      | \$6,255.15 | \$6,268.56 |
| July 11, 2025      | \$6,255.68 | \$6,259.75 |
| July 10, 2025      | \$6,266.80 | \$6,280.46 |
| July 9, 2025       | \$6,243.33 | \$6,263.26 |
| July 8, 2025       | \$6,234.03 | \$6,225.52 |
| July 7, 2025       | \$6,259.04 | \$6,229.98 |
| July 3, 2025       | \$6,246.46 | \$6,279.35 |
| July 2, 2025       | \$6,193.88 | \$6,227.42 |
| July 1, 2025       | \$6,187.25 | \$6,198.01 |
| June 30, 2025      | \$6,193.36 | \$6,204.95 |
| June 27, 2025      | \$6,150.70 | \$6,173.07 |
| June 26, 2025      | \$6,112.09 | \$6,141.02 |
| June 25, 2025      | \$6,104.23 | \$6,092.16 |
| June 24, 2025      | \$6,061.21 | \$6,092.18 |
| June 23, 2025      | \$5,969.67 | \$6,025.17 |
| June 20, 2025      | \$5,999.67 | \$5,967.84 |
| June 18, 2025      | \$5,987.93 | \$5,980.87 |
| June 17, 2025      | \$6,012.15 | \$5,982.72 |
| June 16, 2025      | \$6,004.00 | \$6,033.11 |
| June 13, 2025      | \$6,000.56 | \$5,976.97 |
| June 12, 2025      | \$6,009.90 | \$6,045.26 |
| June 11, 2025      | \$6,049.38 | \$6,022.24 |
| June 10, 2025      | \$6,009.91 | \$6,038.81 |
| June 9, 2025       | \$6,004.63 | \$6,005.88 |
| June 6, 2025       | \$5,987.06 | \$6,000.36 |
| June 5, 2025       | \$5,985.67 | \$5,939.30 |
| June 4, 2025       | \$5,978.94 | \$5,970.81 |
| June 3, 2025       | \$5,938.56 | \$5,970.37 |
| June 2, 2025       | \$5,896.68 | \$5,935.94 |
| May 30, 2025       | \$5,903.67 | \$5,911.69 |
| May 29, 2025       | \$5,939.96 | \$5,912.17 |
| May 28, 2025       | \$5,925.54 | \$5,888.55 |
| May 27, 2025       | \$5,854.07 | \$5,921.54 |
| May 23, 2025       | \$5,781.89 | \$5,802.82 |
| May 22, 2025       | \$5,841.26 | \$5,842.01 |
| May 21, 2025       | \$5,910.18 | \$5,844.61 |
| May 20, 2025       | \$5,944.66 | \$5,940.46 |
| May 19, 2025       | \$5,902.88 | \$5,963.60 |
| May 16, 2025       | \$5,929.09 | \$5,958.38 |
| May 15, 2025       | \$5,869.82 | \$5,916.93 |
| May 14, 2025       | \$5,896.74 | \$5,892.58 |
| May 13, 2025       | \$5,854.15 | \$5,886.55 |
| May 12, 2025       | \$5,807.20 | \$5,844.19 |
| May 9, 2025        | \$5,679.65 | \$5,659.91 |
| May 8, 2025        | \$5,663.60 | \$5,663.94 |
| May 7, 2025        | \$5,614.18 | \$5,631.28 |
| May 6, 2025        | \$5,605.87 | \$5,606.91 |
| May 5, 2025        | \$5,655.32 | \$5,650.38 |
| May 2, 2025        | \$5,645.88 | \$5,686.67 |
| May 1, 2025        | \$5,625.14 | \$5,604.14 |
| April 30, 2025     | \$5,499.44 | \$5,569.06 |
| April 29, 2025     | \$5,508.87 | \$5,560.83 |
| April 28, 2025     | \$5,529.22 | \$5,528.75 |
| April 25, 2025     | \$5,489.73 | \$5,525.21 |
| April 24, 2025     | \$5,381.38 | \$5,484.77 |
| April 23, 2025     | \$5,395.92 | \$5,375.86 |
| April 22, 2025     | \$5,207.67 | \$5,287.76 |
| April 21, 2025     | \$5,232.94 | \$5,158.20 |
| April 17, 2025     | \$5,305.45 | \$5,282.70 |
| April 16, 2025     | \$5,335.75 | \$5,275.70 |
| April 15, 2025     | \$5,411.99 | \$5,396.63 |
| April 14, 2025     | \$5,441.96 | \$5,405.97 |
| April 11, 2025     | \$5,255.56 | \$5,363.36 |
| April 10, 2025     | \$5,353.15 | \$5,268.05 |
| April 9, 2025      | \$4,965.28 | \$5,456.90 |
| April 8, 2025      | \$5,193.57 | \$4,982.77 |
| April 7, 2025      | \$4,953.79 | \$5,062.25 |
| April 4, 2025      | \$5,292.14 | \$5,074.08 |
| April 3, 2025      | \$5,492.74 | \$5,396.52 |
| April 2, 2025      | \$5,580.76 | \$5,670.97 |
| April 1, 2025      | \$5,597.53 | \$5,633.07 |
| March 31, 2025     | \$5,527.91 | \$5,611.85 |
| March 28, 2025     | \$5,679.20 | \$5,580.94 |
| March 27, 2025     | \$5,695.64 | \$5,693.31 |
| March 26, 2025     | \$5,771.66 | \$5,712.20 |
| March 25, 2025     | \$5,775.96 | \$5,776.65 |
| March 24, 2025     | \$5,718.08 | \$5,767.57 |
| March 21, 2025     | \$5,630.73 | \$5,667.56 |
| March 20, 2025     | \$5,646.92 | \$5,662.89 |
| March 19, 2025     | \$5,632.37 | \$5,675.29 |
| March 18, 2025     | \$5,654.53 | \$5,614.66 |
| March 17, 2025     | \$5,635.60 | \$5,675.12 |
| March 14, 2025     | \$5,563.85 | \$5,638.94 |
| March 13, 2025     | \$5,594.45 | \$5,521.52 |
| March 12, 2025     | \$5,624.84 | \$5,599.30 |
| March 11, 2025     | \$5,603.65 | \$5,572.07 |
| March 10, 2025     | \$5,705.37 | \$5,614.56 |
| March 7, 2025      | \$5,726.01 | \$5,770.20 |
| March 6, 2025      | \$5,785.87 | \$5,738.52 |
| March 5, 2025      | \$5,781.36 | \$5,842.63 |
| March 4, 2025      | \$5,811.98 | \$5,778.15 |
| March 3, 2025      | \$5,968.33 | \$5,849.72 |
| February 28, 2025  | \$5,856.74 | \$5,954.50 |
| February 27, 2025  | \$5,981.88 | \$5,861.57 |
| February 26, 2025  | \$5,970.87 | \$5,956.06 |
| February 25, 2025  | \$5,982.73 | \$5,955.25 |
| February 24, 2025  | \$6,026.69 | \$5,983.25 |
| February 21, 2025  | \$6,114.10 | \$6,013.13 |
| February 20, 2025  | \$6,134.50 | \$6,117.52 |
| February 19, 2025  | \$6,117.76 | \$6,144.15 |
| February 18, 2025  | \$6,121.60 | \$6,129.58 |
| February 14, 2025  | \$6,115.52 | \$6,114.63 |
| February 13, 2025  | \$6,060.59 | \$6,115.07 |
| February 12, 2025  | \$6,025.08 | \$6,051.97 |
| February 11, 2025  | \$6,049.32 | \$6,068.50 |
| February 10, 2025  | \$6,046.40 | \$6,066.44 |
| February 7, 2025   | \$6,083.13 | \$6,025.99 |
| February 6, 2025   | \$6,072.22 | \$6,083.57 |
| February 5, 2025   | \$6,020.45 | \$6,061.48 |
| February 4, 2025   | \$5,998.14 | \$6,037.88 |
| February 3, 2025   | \$5,969.65 | \$5,994.57 |
| January 31, 2025   | \$6,096.79 | \$6,040.53 |
| January 30, 2025   | \$6,050.75 | \$6,071.17 |
| January 29, 2025   | \$6,057.70 | \$6,039.31 |
| January 28, 2025   | \$6,026.97 | \$6,067.70 |
| January 27, 2025   | \$5,969.04 | \$6,012.28 |
| January 24, 2025   | \$6,121.43 | \$6,101.24 |
| January 23, 2025   | \$6,076.32 | \$6,118.71 |
| January 22, 2025   | \$6,081.39 | \$6,086.37 |
| January 21, 2025   | \$6,014.12 | \$6,049.24 |
| January 17, 2025   | \$5,995.40 | \$5,996.66 |
| January 16, 2025   | \$5,963.61 | \$5,937.34 |
| January 15, 2025   | \$5,905.21 | \$5,949.91 |
| January 14, 2025   | \$5,859.27 | \$5,842.91 |
| January 13, 2025   | \$5,782.02 | \$5,836.22 |
| January 10, 2025   | \$5,890.35 | \$5,827.04 |
| January 8, 2025    | \$5,910.66 | \$5,918.25 |
| January 7, 2025    | \$5,993.26 | \$5,909.03 |
| January 6, 2025    | \$5,982.81 | \$5,975.38 |
| January 3, 2025    | \$5,891.07 | \$5,942.47 |
| January 2, 2025    | \$5,903.26 | \$5,868.55 |

A column of booleans (here, whether a nuclide is stable) is filtered by one of its values, shown as the table shows them.

``` python
from great_tables.data import nuclides

nuclides_mini = nuclides[["nuclide", "z", "n", "is_stable"]].head(20).assign(
    is_stable=lambda df: df["is_stable"] == "TRUE"
)

(
    GTI(nuclides_mini)
    .fmt_tf(columns="is_stable", tf_style="yes-no")
    .i_cols_filter(columns="is_stable")
)
```

| nuclide       | z   | n   | is_stable |
|---------------|-----|-----|-----------|
| ^{1}\_{1}H0   | 1   | 0   | yes       |
| ^{2}\_{1}H1   | 1   | 1   | yes       |
| ^{3}\_{1}H2   | 1   | 2   | no        |
| ^{4}\_{1}H3   | 1   | 3   | no        |
| ^{5}\_{1}H4   | 1   | 4   | no        |
| ^{6}\_{1}H5   | 1   | 5   | no        |
| ^{7}\_{1}H6   | 1   | 6   | no        |
| ^{3}\_{2}He1  | 2   | 1   | yes       |
| ^{4}\_{2}He2  | 2   | 2   | yes       |
| ^{5}\_{2}He3  | 2   | 3   | no        |
| ^{6}\_{2}He4  | 2   | 4   | no        |
| ^{7}\_{2}He5  | 2   | 5   | no        |
| ^{8}\_{2}He6  | 2   | 6   | no        |
| ^{9}\_{2}He7  | 2   | 7   | no        |
| ^{10}\_{2}He8 | 2   | 8   | no        |
| ^{4}\_{3}Li1  | 3   | 1   | no        |
| ^{5}\_{3}Li2  | 3   | 2   | no        |
| ^{6}\_{3}Li3  | 3   | 3   | yes       |
| ^{7}\_{3}Li4  | 3   | 4   | yes       |
| ^{8}\_{3}Li5  | 3   | 5   | no        |
