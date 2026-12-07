# GTI.i_cols_profile()

Show how the columns' values are spread, in a small plot under their labels.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/gti.py#L1491-L1606)

``` python
GTI.i_cols_profile(
    columns=None,
    plot="auto",
)
```

Before readers sort or filter a column, a profile shows them what's in it: the range of its numbers or dates and where most of them are, its most common values, and how many are missing, so that they can see where to start.

A column's profile is a plot under its label of the values in the rows the table shows: a histogram of its numbers or dates (`"histogram"`: how many rows have a value in each of up to 20 equal ranges, from the column's lowest value to its highest; or one per value, for whole numbers or days a few apart), or a strip of its most common values (`"top"`: each value's segment as wide as its share of the column's rows, and named in it if the name fits; the 5 that most rows have, with a segment for the other values in more than one row and one for the values in one row each). A column with missing values has a red bar of them too, last (marked "∅" under a histogram), and a column whose values are each in one row (with more than 6 of them) says how many there are rather than drawing a strip. Under the plot are the lowest and highest values the rows show (for a histogram) or the number of values they have (for the others), as the table formats them, and the share of the rows with a missing value. Pointing at a bar shows its values and its number of rows. As the reader searches and filters the table, the profiles show only the rows that are left (their ranges and values stay the same, so that they're easy to compare), but not as the table is sorted, or paged. Profiles are off by default, and aren't shown in a table stacked as cards.

Each call sets the profiles of the columns it's given, so that some columns can have one plot, and others another; a later call for a column replaces what an earlier one set.

A double click or a double tap on a profile (or Enter on it) opens a larger view of it, under its column's label: its whole caption, and its plot, with axes and the number of rows in each bar. The [*Column Profiles*](../user-guide/gti-tables.md#column-profiles) section of the **User Guide** has more examples.

## Parameters

`columns: SelectExpr = None`  
The columns to profile: a column name, a list of them, or a selector (e.g., Polars' `cs.numeric()`). With `None` (the default), every column but the stub (which can be named). The row group column can't be profiled, and neither can a column left out of the table.

`plot: ProfilePlot | None = "auto"`  
The plot: `"histogram"` (for columns of numbers, dates, or dates and times), or `"top"` (the most common values), or `"auto"` to choose by the column: a histogram for numbers and dates, and the most common values otherwise. With `None`, the columns have no profile.

## Returns

`GTI`  
The GTI object is returned.

## Examples

Here's a table of Ontario's municipalities with a profile of their statuses (their most common ones) and of their populations (a histogram), which follow the rows a search or a filter leaves (try searching for "county").

``` python
from great_tables import GTI
from great_tables.data import towny

(
    GTI(
        towny[["name", "status", "density_2021", "population_2021"]],
        rowname_col="name",
    )
    .fmt_integer(columns=["density_2021", "population_2021"])
    .i_cols_filter(columns="status")
    .i_cols_profile(columns=["status", "density_2021", "population_2021"])
)
```

|  | status | density_2021 | population_2021 |
|----|----|----|----|
| Addington Highlands | lower-tier | 2 | 2,534 |
| Adelaide Metcalfe | lower-tier | 9 | 3,011 |
| Adjala-Tosorontio | lower-tier | 30 | 10,989 |
| Admaston/Bromley | lower-tier | 6 | 2,995 |
| Ajax | lower-tier | 1,901 | 126,666 |
| Alberton | single-tier | 8 | 954 |
| Alfred and Plantagenet | lower-tier | 25 | 9,949 |
| Algonquin Highlands | lower-tier | 3 | 2,588 |
| Alnwick/Haldimand | lower-tier | 19 | 7,473 |
| Amaranth | lower-tier | 16 | 4,327 |
| Amherstburg | lower-tier | 128 | 23,524 |
| The Archipelago | single-tier | 2 | 979 |
| Armour | single-tier | 9 | 1,459 |
| Armstrong | single-tier | 13 | 1,199 |
| Arnprior | lower-tier | 738 | 9,629 |
| Arran-Elderslie | lower-tier | 15 | 6,913 |
| Ashfield-Colborne-Wawanosh | lower-tier | 10 | 5,884 |
| Asphodel-Norwood | lower-tier | 29 | 4,658 |
| Assiginack | single-tier | 4 | 1,008 |
| Athens | lower-tier | 23 | 3,042 |
| Atikokan | single-tier | 8 | 2,642 |
| Augusta | lower-tier | 24 | 7,386 |
| Aurora | lower-tier | 1,241 | 62,057 |
| Aylmer | lower-tier | 1,209 | 7,699 |
| Baldwin | single-tier | 7 | 579 |
| Bancroft | lower-tier | 18 | 4,065 |
| Barrie | single-tier | 1,493 | 147,829 |
| Bayham | lower-tier | 29 | 7,096 |
| Beckwith | lower-tier | 38 | 9,021 |
| Belleville | single-tier | 223 | 55,071 |
| Billings | single-tier | 4 | 753 |
| Black River-Matheson | single-tier | 2 | 2,572 |
| Blandford-Blenheim | lower-tier | 20 | 7,565 |
| Blind River | single-tier | 7 | 3,422 |
| The Blue Mountains | lower-tier | 33 | 9,390 |
| Bluewater | lower-tier | 18 | 7,540 |
| Bonfield | single-tier | 10 | 2,146 |
| Bonnechere Valley | lower-tier | 7 | 3,898 |
| Bracebridge | lower-tier | 28 | 17,305 |
| Bradford West Gwillimbury | lower-tier | 214 | 42,880 |
| Brampton | lower-tier | 2,469 | 656,480 |
| Brant | single-tier | 48 | 39,474 |
| Brantford | single-tier | 1,061 | 104,688 |
| Brethour | single-tier | 1 | 105 |
| Brighton | lower-tier | 54 | 12,108 |
| Brock | lower-tier | 30 | 12,567 |
| Brockton | lower-tier | 17 | 9,784 |
| Brockville | single-tier | 1,058 | 22,116 |
| Brooke-Alvinston | lower-tier | 8 | 2,359 |
| Bruce Mines | single-tier | 96 | 582 |
| Brudenell, Lyndoch and Raglan | lower-tier | 2 | 1,552 |
| Burk's Falls | single-tier | 310 | 957 |
| Burlington | lower-tier | 1,004 | 186,948 |
| Burpee and Mills | single-tier | 2 | 382 |
| Caledon | lower-tier | 111 | 76,581 |
| Callander | single-tier | 38 | 3,964 |
| Calvin | single-tier | 4 | 557 |
| Cambridge | lower-tier | 1,226 | 138,479 |
| Carleton Place | lower-tier | 1,259 | 12,517 |
| Carling | single-tier | 6 | 1,491 |
| Carlow/Mayo | lower-tier | 2 | 953 |
| Casey | single-tier | 4 | 341 |
| Casselman | lower-tier | 772 | 3,960 |
| Cavan Monaghan | lower-tier | 33 | 10,016 |
| Central Elgin | lower-tier | 49 | 13,746 |
| Central Frontenac | lower-tier | 5 | 4,892 |
| Central Huron | lower-tier | 17 | 7,799 |
| Central Manitoulin | single-tier | 5 | 2,235 |
| Centre Hastings | lower-tier | 22 | 4,801 |
| Centre Wellington | lower-tier | 76 | 31,093 |
| Chamberlain | single-tier | 3 | 311 |
| Champlain | lower-tier | 42 | 8,665 |
| Chapleau | single-tier | 147 | 1,942 |
| Chapple | single-tier | 1 | 763 |
| Charlton and Dack | single-tier | 7 | 686 |
| Chatham-Kent | single-tier | 42 | 103,988 |
| Chatsworth | lower-tier | 12 | 7,080 |
| Chisholm | single-tier | 6 | 1,312 |
| Clarence-Rockland | lower-tier | 89 | 26,505 |
| Clarington | lower-tier | 166 | 101,427 |
| Clearview | lower-tier | 27 | 14,814 |
| Cobalt | single-tier | 478 | 989 |
| Cobourg | lower-tier | 916 | 20,519 |
| Cochrane | single-tier | 10 | 5,390 |
| Cockburn Island | single-tier | 0 | 16 |
| Coleman | single-tier | 3 | 517 |
| Collingwood | lower-tier | 748 | 24,811 |
| Conmee | single-tier | 5 | 798 |
| Cornwall | single-tier | 778 | 47,845 |
| Cramahe | lower-tier | 32 | 6,509 |
| Dawn-Euphemia | lower-tier | 4 | 1,968 |
| Dawson | single-tier | 1 | 399 |
| Deep River | lower-tier | 83 | 4,175 |
| Deseronto | lower-tier | 693 | 1,747 |
| Dorion | single-tier | 2 | 375 |
| Douro-Dummer | lower-tier | 17 | 7,632 |
| Drummond/North Elmsley | lower-tier | 22 | 8,183 |
| Dryden | single-tier | 113 | 7,388 |
| Dubreuilville | single-tier | 7 | 576 |
| Dutton/Dunwich | lower-tier | 14 | 4,152 |
| Dysart, Dudley, Harcourt, Guilford, Harburn, Bruton, Havelock, Eyre and Clyde | lower-tier | 5 | 7,182 |
| Ear Falls | single-tier | 3 | 924 |
| East Ferris | single-tier | 33 | 4,946 |
| East Garafraxa | lower-tier | 17 | 2,794 |
| East Gwillimbury | lower-tier | 141 | 34,637 |
| East Hawkesbury | lower-tier | 15 | 3,418 |
| East Zorra-Tavistock | lower-tier | 32 | 7,841 |
| Edwardsburgh/Cardinal | lower-tier | 24 | 7,505 |
| Elizabethtown-Kitley | lower-tier | 17 | 9,545 |
| Elliot Lake | single-tier | 16 | 11,372 |
| Emo | single-tier | 6 | 1,204 |
| Englehart | single-tier | 494 | 1,442 |
| Enniskillen | lower-tier | 8 | 2,825 |
| Erin | lower-tier | 40 | 11,981 |
| Espanola | single-tier | 64 | 5,185 |
| Essa | lower-tier | 82 | 22,970 |
| Essex | lower-tier | 76 | 21,216 |
| Evanturel | single-tier | 6 | 502 |
| Faraday | lower-tier | 7 | 1,612 |
| Fauquier-Strickland | single-tier | 0 | 467 |
| Fort Erie | lower-tier | 198 | 32,901 |
| Fort Frances | single-tier | 292 | 7,466 |
| French River | single-tier | 4 | 2,828 |
| Front of Yonge | lower-tier | 21 | 2,595 |
| Frontenac Islands | lower-tier | 11 | 1,930 |
| Gananoque | single-tier | 768 | 5,383 |
| Gauthier | single-tier | 2 | 151 |
| Georgian Bay | lower-tier | 7 | 3,441 |
| Georgian Bluffs | lower-tier | 18 | 11,100 |
| Georgina | lower-tier | 166 | 47,642 |
| Gillies | single-tier | 5 | 441 |
| Goderich | lower-tier | 923 | 7,881 |
| Gordon/Barrie Island | single-tier | 2 | 613 |
| Gore Bay | single-tier | 157 | 808 |
| Grand Valley | lower-tier | 24 | 3,851 |
| Gravenhurst | lower-tier | 27 | 13,157 |
| Greater Madawaska | lower-tier | 3 | 2,864 |
| Greater Napanee | lower-tier | 37 | 16,879 |
| Greater Sudbury | single-tier | 52 | 166,004 |
| Greenstone | single-tier | 2 | 4,309 |
| Grey Highlands | lower-tier | 12 | 10,424 |
| Grimsby | lower-tier | 420 | 28,883 |
| Guelph | single-tier | 1,644 | 143,740 |
| Guelph/Eramosa | lower-tier | 47 | 13,904 |
| Haldimand | single-tier | 39 | 49,216 |
| Halton Hills | lower-tier | 227 | 62,951 |
| Hamilton | lower-tier | 43 | 11,059 |
| Hamilton | single-tier | 509 | 569,353 |
| Hanover | lower-tier | 815 | 7,967 |
| Harley | single-tier | 6 | 524 |
| Harris | single-tier | 11 | 530 |
| Hastings Highlands | lower-tier | 5 | 4,385 |
| Havelock-Belmont-Methuen | lower-tier | 10 | 5,083 |
| Hawkesbury | lower-tier | 1,009 | 10,194 |
| Head, Clara and Maria | lower-tier | 0 | 267 |
| Hearst | single-tier | 49 | 4,794 |
| Highlands East | lower-tier | 6 | 3,830 |
| Hilliard | single-tier | 2 | 215 |
| Hilton | single-tier | 3 | 382 |
| Hilton Beach | single-tier | 79 | 198 |
| Hornepayne | single-tier | 5 | 968 |
| Horton | lower-tier | 20 | 3,182 |
| Howick | lower-tier | 14 | 4,045 |
| Hudson | single-tier | 6 | 530 |
| Huntsville | lower-tier | 30 | 21,147 |
| Huron East | lower-tier | 14 | 9,512 |
| Huron Shores | single-tier | 4 | 1,860 |
| Huron-Kinloss | lower-tier | 18 | 7,723 |
| Ignace | single-tier | 17 | 1,206 |
| Ingersoll | lower-tier | 1,076 | 13,693 |
| Innisfil | lower-tier | 165 | 43,326 |
| Iroquois Falls | single-tier | 7 | 4,418 |
| James | single-tier | 4 | 348 |
| Jocelyn | single-tier | 2 | 314 |
| Johnson | single-tier | 6 | 749 |
| Joly | single-tier | 2 | 293 |
| Kapuskasing | single-tier | 96 | 8,057 |
| Kawartha Lakes | single-tier | 26 | 79,247 |
| Kearney | single-tier | 2 | 974 |
| Kenora | single-tier | 71 | 14,967 |
| Kerns | single-tier | 4 | 330 |
| Killaloe, Hagarty and Richards | lower-tier | 6 | 2,410 |
| Killarney | single-tier | 0 | 397 |
| Kincardine | lower-tier | 23 | 12,268 |
| King | lower-tier | 82 | 27,333 |
| Kingston | single-tier | 293 | 132,485 |
| Kingsville | lower-tier | 90 | 22,119 |
| Kirkland Lake | single-tier | 30 | 7,750 |
| Kitchener | lower-tier | 1,878 | 256,885 |
| La Vallee | single-tier | 3 | 788 |
| Laird | single-tier | 11 | 1,121 |
| Lake of Bays | lower-tier | 6 | 3,759 |
| Lake of the Woods | single-tier | 0 | 308 |
| Lakeshore | lower-tier | 76 | 40,410 |
| Lambton Shores | lower-tier | 36 | 11,876 |
| Lanark Highlands | lower-tier | 6 | 5,737 |
| Larder Lake | single-tier | 3 | 745 |
| LaSalle | lower-tier | 504 | 32,721 |
| Latchford | single-tier | 2 | 355 |
| Laurentian Hills | lower-tier | 5 | 2,885 |
| Laurentian Valley | lower-tier | 18 | 9,450 |
| Leamington | lower-tier | 114 | 29,680 |
| Leeds and the Thousand Islands | lower-tier | 16 | 9,804 |
| Limerick | lower-tier | 2 | 436 |
| Lincoln | lower-tier | 158 | 25,719 |
| London | single-tier | 1,004 | 422,324 |
| Loyalist | lower-tier | 52 | 17,943 |
| Lucan Biddulph | lower-tier | 34 | 5,680 |
| Macdonald, Meredith and Aberdeen Additional | single-tier | 9 | 1,513 |
| Machar | single-tier | 5 | 969 |
| Machin | single-tier | 3 | 1,012 |
| Madawaska Valley | lower-tier | 6 | 3,927 |
| Madoc | lower-tier | 8 | 2,233 |
| Magnetawan | single-tier | 3 | 1,753 |
| Malahide | lower-tier | 24 | 9,308 |
| Manitouwadge | single-tier | 6 | 1,974 |
| Mapleton | lower-tier | 20 | 10,839 |
| Marathon | single-tier | 19 | 3,138 |
| Markham | lower-tier | 1,605 | 338,503 |
| Markstay-Warren | single-tier | 5 | 2,708 |
| Marmora and Lake | lower-tier | 8 | 4,267 |
| Matachewan | single-tier | 0 | 268 |
| Mattawa | single-tier | 513 | 1,881 |
| Mattawan | single-tier | 1 | 153 |
| Mattice-Val Côté | single-tier | 1 | 542 |
| McDougall | single-tier | 10 | 2,744 |
| McGarry | single-tier | 7 | 579 |
| McKellar | single-tier | 8 | 1,419 |
| McMurrich/Monteith | single-tier | 3 | 907 |
| McNab/Braeside | lower-tier | 30 | 7,591 |
| Meaford | lower-tier | 20 | 11,485 |
| Melancthon | lower-tier | 10 | 3,132 |
| Merrickville-Wolford | lower-tier | 15 | 3,135 |
| Middlesex Centre | lower-tier | 32 | 18,928 |
| Midland | lower-tier | 504 | 17,817 |
| Milton | lower-tier | 366 | 132,979 |
| Minden Hills | lower-tier | 8 | 6,971 |
| Minto | lower-tier | 30 | 9,094 |
| Mississauga | lower-tier | 2,453 | 717,961 |
| Mississippi Mills | lower-tier | 29 | 14,740 |
| Mono | lower-tier | 34 | 9,421 |
| Montague | lower-tier | 14 | 3,914 |
| Moonbeam | single-tier | 5 | 1,157 |
| Moosonee | single-tier | 3 | 1,512 |
| Morley | single-tier | 1 | 493 |
| Morris-Turnberry | lower-tier | 10 | 3,590 |
| Mulmur | lower-tier | 12 | 3,571 |
| Muskoka Lakes | lower-tier | 10 | 7,652 |
| Nairn and Hyman | single-tier | 2 | 373 |
| The Nation | lower-tier | 20 | 13,350 |
| Neebing | single-tier | 3 | 2,241 |
| New Tecumseth | lower-tier | 160 | 43,948 |
| Newbury | lower-tier | 249 | 440 |
| Newmarket | lower-tier | 2,284 | 87,942 |
| Niagara Falls | lower-tier | 449 | 94,415 |
| Niagara-on-the-Lake | lower-tier | 145 | 19,088 |
| Nipigon | single-tier | 14 | 1,473 |
| Nipissing | single-tier | 5 | 1,769 |
| Norfolk | single-tier | 42 | 67,490 |
| North Algona Wilberforce | lower-tier | 8 | 3,111 |
| North Bay | single-tier | 167 | 52,662 |
| North Dumfries | lower-tier | 56 | 10,619 |
| North Dundas | lower-tier | 22 | 11,304 |
| North Frontenac | lower-tier | 2 | 2,285 |
| North Glengarry | lower-tier | 16 | 10,144 |
| North Grenville | lower-tier | 51 | 17,964 |
| North Huron | lower-tier | 28 | 5,052 |
| North Kawartha | lower-tier | 4 | 2,877 |
| North Middlesex | lower-tier | 11 | 6,307 |
| North Perth | lower-tier | 32 | 15,538 |
| The North Shore | single-tier | 2 | 531 |
| North Stormont | lower-tier | 14 | 7,400 |
| Northeastern Manitoulin and the Islands | single-tier | 5 | 2,641 |
| Northern Bruce Peninsula | lower-tier | 6 | 4,404 |
| Norwich | lower-tier | 26 | 11,151 |
| Oakville | lower-tier | 1,538 | 213,759 |
| O'Connor | single-tier | 6 | 689 |
| Oil Springs | lower-tier | 79 | 647 |
| Oliver Paipoonge | single-tier | 17 | 6,035 |
| Opasatika | single-tier | 1 | 200 |
| Orangeville | lower-tier | 1,990 | 30,167 |
| Orillia | single-tier | 1,171 | 33,411 |
| Oro-Medonte | lower-tier | 39 | 23,017 |
| Oshawa | lower-tier | 1,204 | 175,383 |
| Otonabee-South Monaghan | lower-tier | 20 | 7,087 |
| Ottawa | single-tier | 365 | 1,017,449 |
| Owen Sound | lower-tier | 893 | 21,612 |
| Papineau-Cameron | single-tier | 2 | 982 |
| Parry Sound | single-tier | 525 | 6,879 |
| Pelee | single-tier | 6 | 230 |
| Pelham | lower-tier | 144 | 18,192 |
| Pembroke | single-tier | 1,003 | 14,364 |
| Penetanguishene | lower-tier | 396 | 10,077 |
| Perry | single-tier | 14 | 2,650 |
| Perth | lower-tier | 530 | 6,469 |
| Perth East | lower-tier | 18 | 12,595 |
| Perth South | lower-tier | 10 | 3,776 |
| Petawawa | lower-tier | 110 | 18,160 |
| Peterborough | single-tier | 1,292 | 83,651 |
| Petrolia | lower-tier | 483 | 6,013 |
| Pickering | lower-tier | 429 | 99,186 |
| Pickle Lake | single-tier | 2 | 398 |
| Plummer Additional | single-tier | 3 | 757 |
| Plympton-Wyoming | lower-tier | 26 | 8,308 |
| Point Edward | lower-tier | 585 | 1,930 |
| Port Colborne | lower-tier | 164 | 20,033 |
| Port Hope | lower-tier | 62 | 17,294 |
| Powassan | single-tier | 15 | 3,346 |
| Prescott | single-tier | 826 | 4,078 |
| Prince | single-tier | 11 | 975 |
| Prince Edward | single-tier | 24 | 25,704 |
| Puslinch | lower-tier | 37 | 7,944 |
| Quinte West | single-tier | 94 | 46,560 |
| Rainy River | single-tier | 241 | 752 |
| Ramara | lower-tier | 25 | 10,377 |
| Red Lake | single-tier | 7 | 4,094 |
| Red Rock | single-tier | 14 | 895 |
| Renfrew | lower-tier | 639 | 8,190 |
| Richmond Hill | lower-tier | 2,004 | 202,022 |
| Rideau Lakes | lower-tier | 15 | 10,883 |
| Russell | lower-tier | 99 | 19,598 |
| Ryerson | single-tier | 4 | 745 |
| Sables-Spanish Rivers | single-tier | 4 | 3,237 |
| Sarnia | lower-tier | 440 | 72,047 |
| Saugeen Shores | lower-tier | 93 | 15,908 |
| Sault Ste. Marie | single-tier | 325 | 72,051 |
| Schreiber | single-tier | 29 | 1,039 |
| Scugog | lower-tier | 45 | 21,581 |
| Seguin | single-tier | 9 | 5,280 |
| Selwyn | lower-tier | 59 | 18,653 |
| Severn | lower-tier | 28 | 14,576 |
| Shelburne | lower-tier | 1,371 | 8,994 |
| Shuniah | single-tier | 6 | 3,247 |
| Sioux Lookout | single-tier | 15 | 5,839 |
| Sioux Narrows-Nestor Falls | single-tier | 1 | 727 |
| Smiths Falls | single-tier | 958 | 9,254 |
| Smooth Rock Falls | single-tier | 6 | 1,200 |
| South Algonquin | single-tier | 1 | 1,055 |
| South Bruce | lower-tier | 12 | 5,880 |
| South Bruce Peninsula | lower-tier | 17 | 9,137 |
| South Dundas | lower-tier | 21 | 11,044 |
| South Frontenac | lower-tier | 21 | 20,188 |
| South Glengarry | lower-tier | 22 | 13,330 |
| South Huron | lower-tier | 24 | 10,063 |
| South River | single-tier | 268 | 1,101 |
| South Stormont | lower-tier | 30 | 13,570 |
| Southgate | lower-tier | 14 | 8,716 |
| Southwest Middlesex | lower-tier | 14 | 5,893 |
| South-West Oxford | lower-tier | 21 | 7,583 |
| Southwold | lower-tier | 16 | 4,851 |
| Spanish | single-tier | 6 | 670 |
| Springwater | lower-tier | 40 | 21,701 |
| St. Catharines | lower-tier | 1,422 | 136,803 |
| St. Clair | lower-tier | 24 | 14,659 |
| St. Joseph | single-tier | 11 | 1,426 |
| St. Marys | single-tier | 594 | 7,386 |
| St. Thomas | single-tier | 1,203 | 42,840 |
| St.-Charles | single-tier | 4 | 1,357 |
| Stirling-Rawdon | lower-tier | 18 | 5,015 |
| Stone Mills | lower-tier | 11 | 7,826 |
| Stratford | single-tier | 1,107 | 33,232 |
| Strathroy-Caradoc | lower-tier | 88 | 23,871 |
| Strong | single-tier | 10 | 1,566 |
| Sundridge | single-tier | 417 | 938 |
| Tarbutt | single-tier | 11 | 573 |
| Tay | lower-tier | 80 | 11,091 |
| Tay Valley | lower-tier | 11 | 5,925 |
| Tecumseh | lower-tier | 246 | 23,300 |
| Tehkummah | single-tier | 3 | 450 |
| Temagami | single-tier | 0 | 862 |
| Temiskaming Shores | single-tier | 55 | 9,634 |
| Terrace Bay | single-tier | 10 | 1,528 |
| Thames Centre | lower-tier | 32 | 13,980 |
| Thessalon | single-tier | 288 | 1,260 |
| Thornloe | single-tier | 14 | 92 |
| Thorold | lower-tier | 286 | 23,816 |
| Thunder Bay | single-tier | 332 | 108,843 |
| Tillsonburg | lower-tier | 839 | 18,615 |
| Timmins | single-tier | 14 | 41,145 |
| Tiny | lower-tier | 39 | 12,966 |
| Toronto | single-tier | 4,428 | 2,794,356 |
| Trent Hills | lower-tier | 27 | 13,861 |
| Trent Lakes | lower-tier | 8 | 6,439 |
| Tudor and Cashel | lower-tier | 2 | 740 |
| Tweed | lower-tier | 7 | 6,067 |
| Tyendinaga | lower-tier | 15 | 4,538 |
| Uxbridge | lower-tier | 51 | 21,556 |
| Val Rita-Harty | single-tier | 2 | 757 |
| Vaughan | lower-tier | 1,186 | 323,103 |
| Wainfleet | lower-tier | 32 | 6,887 |
| Warwick | lower-tier | 13 | 3,641 |
| Wasaga Beach | lower-tier | 433 | 24,862 |
| Waterloo | lower-tier | 1,896 | 121,436 |
| Wawa | single-tier | 7 | 2,705 |
| Welland | lower-tier | 687 | 55,750 |
| Wellesley | lower-tier | 41 | 11,318 |
| Wellington North | lower-tier | 24 | 12,431 |
| West Elgin | lower-tier | 16 | 5,060 |
| West Grey | lower-tier | 15 | 13,131 |
| West Lincoln | lower-tier | 40 | 15,454 |
| West Nipissing | single-tier | 7 | 14,583 |
| West Perth | lower-tier | 16 | 9,038 |
| Westport | lower-tier | 290 | 634 |
| Whitby | lower-tier | 944 | 138,501 |
| Whitchurch-Stouffville | lower-tier | 242 | 49,864 |
| White River | single-tier | 6 | 557 |
| Whitestone | single-tier | 1 | 1,075 |
| Whitewater | lower-tier | 13 | 7,225 |
| Wilmot | lower-tier | 81 | 21,429 |
| Windsor | single-tier | 1,573 | 229,660 |
| Wollaston | lower-tier | 3 | 721 |
| Woodstock | lower-tier | 827 | 46,705 |
| Woolwich | lower-tier | 83 | 26,999 |
| Zorra | lower-tier | 16 | 8,628 |

A column of dates (here, made from the dataset's text) has a histogram of them, from its first date to its last.

``` python
import pandas as pd
from great_tables.data import sp500

sp500_2025 = sp500[sp500["date"] >= "2025-01-01"].assign(
    date=lambda df: pd.to_datetime(df["date"])
)

(
    GTI(sp500_2025[["date", "open", "close", "volume"]])
    .fmt_date(columns="date", date_style="month_day_year")
    .fmt_currency(columns=["open", "close"])
    .fmt_number(columns="volume", compact=True)
    .i_cols_profile()
)
```

| date               | open       | close      | volume |
|--------------------|------------|------------|--------|
| December 31, 2025  | \$6,898.82 | \$6,845.50 | 3.26B  |
| December 30, 2025  | \$6,900.44 | \$6,896.24 | 3.31B  |
| December 29, 2025  | \$6,903.60 | \$6,905.74 | 3.54B  |
| December 26, 2025  | \$6,936.02 | \$6,929.94 | 2.59B  |
| December 24, 2025  | \$6,904.91 | \$6,932.05 | 1.80B  |
| December 23, 2025  | \$6,872.41 | \$6,909.79 | 3.82B  |
| December 22, 2025  | \$6,865.21 | \$6,878.49 | 4.47B  |
| December 19, 2025  | \$6,792.62 | \$6,834.50 | 8.55B  |
| December 18, 2025  | \$6,778.06 | \$6,774.76 | 5.10B  |
| December 17, 2025  | \$6,802.88 | \$6,721.43 | 5.12B  |
| December 16, 2025  | \$6,800.12 | \$6,800.26 | 4.98B  |
| December 15, 2025  | \$6,860.19 | \$6,816.51 | 4.98B  |
| December 12, 2025  | \$6,886.85 | \$6,827.41 | 4.91B  |
| December 11, 2025  | \$6,861.30 | \$6,901.00 | 5.02B  |
| December 10, 2025  | \$6,833.49 | \$6,886.68 | 5.53B  |
| December 9, 2025   | \$6,840.61 | \$6,840.51 | 4.51B  |
| December 8, 2025   | \$6,875.20 | \$6,846.51 | 4.76B  |
| December 5, 2025   | \$6,866.32 | \$6,870.40 | 4.94B  |
| December 4, 2025   | \$6,866.47 | \$6,857.12 | 4.87B  |
| December 3, 2025   | \$6,815.29 | \$6,849.72 | 4.74B  |
| December 2, 2025   | \$6,830.96 | \$6,829.37 | 4.58B  |
| December 1, 2025   | \$6,812.30 | \$6,812.63 | 4.55B  |
| November 28, 2025  | \$6,822.52 | \$6,849.09 | 2.56B  |
| November 26, 2025  | \$6,793.55 | \$6,812.61 | 4.48B  |
| November 25, 2025  | \$6,697.03 | \$6,765.88 | 5.00B  |
| November 24, 2025  | \$6,636.54 | \$6,705.12 | 6.04B  |
| November 21, 2025  | \$6,555.77 | \$6,602.99 | 5.93B  |
| November 20, 2025  | \$6,737.93 | \$6,538.76 | 5.60B  |
| November 19, 2025  | \$6,625.84 | \$6,642.16 | 5.02B  |
| November 18, 2025  | \$6,641.19 | \$6,617.32 | 5.16B  |
| November 17, 2025  | \$6,713.61 | \$6,672.41 | 5.20B  |
| November 14, 2025  | \$6,672.14 | \$6,734.11 | 5.04B  |
| November 13, 2025  | \$6,826.47 | \$6,737.49 | 5.47B  |
| November 12, 2025  | \$6,867.77 | \$6,850.92 | 5.29B  |
| November 11, 2025  | \$6,815.64 | \$6,846.61 | 4.98B  |
| November 10, 2025  | \$6,785.36 | \$6,832.43 | 5.37B  |
| November 7, 2025   | \$6,696.18 | \$6,728.80 | 5.93B  |
| November 6, 2025   | \$6,787.59 | \$6,720.32 | 6.05B  |
| November 5, 2025   | \$6,769.77 | \$6,796.29 | 5.94B  |
| November 4, 2025   | \$6,788.52 | \$6,771.55 | 5.74B  |
| November 3, 2025   | \$6,882.32 | \$6,851.97 | 6.07B  |
| October 31, 2025   | \$6,879.17 | \$6,840.20 | 6.40B  |
| October 30, 2025   | \$6,860.50 | \$6,822.34 | 6.05B  |
| October 29, 2025   | \$6,910.95 | \$6,890.59 | 6.28B  |
| October 28, 2025   | \$6,897.74 | \$6,890.89 | 5.70B  |
| October 27, 2025   | \$6,845.46 | \$6,875.16 | 5.29B  |
| October 24, 2025   | \$6,772.07 | \$6,791.69 | 5.06B  |
| October 23, 2025   | \$6,703.65 | \$6,738.44 | 5.57B  |
| October 22, 2025   | \$6,741.34 | \$6,699.40 | 5.71B  |
| October 21, 2025   | \$6,736.75 | \$6,735.35 | 5.25B  |
| October 20, 2025   | \$6,690.05 | \$6,735.13 | 4.67B  |
| October 17, 2025   | \$6,613.27 | \$6,664.01 | 5.36B  |
| October 16, 2025   | \$6,689.02 | \$6,629.07 | 6.05B  |
| October 15, 2025   | \$6,688.27 | \$6,671.06 | 5.63B  |
| October 14, 2025   | \$6,602.49 | \$6,644.31 | 5.67B  |
| October 13, 2025   | \$6,622.53 | \$6,654.72 | 5.30B  |
| October 10, 2025   | \$6,740.49 | \$6,552.51 | 6.60B  |
| October 9, 2025    | \$6,760.50 | \$6,735.11 | 5.39B  |
| October 8, 2025    | \$6,723.87 | \$6,753.72 | 5.38B  |
| October 7, 2025    | \$6,746.14 | \$6,714.59 | 5.55B  |
| October 6, 2025    | \$6,733.86 | \$6,740.28 | 5.60B  |
| October 3, 2025    | \$6,722.14 | \$6,715.79 | 5.71B  |
| October 2, 2025    | \$6,731.31 | \$6,715.35 | 5.42B  |
| October 1, 2025    | \$6,664.92 | \$6,711.20 | 6.04B  |
| September 30, 2025 | \$6,656.19 | \$6,688.46 | 6.06B  |
| September 29, 2025 | \$6,661.58 | \$6,661.21 | 5.36B  |
| September 26, 2025 | \$6,615.38 | \$6,643.70 | 5.10B  |
| September 25, 2025 | \$6,608.19 | \$6,604.72 | 5.87B  |
| September 24, 2025 | \$6,669.79 | \$6,637.97 | 5.46B  |
| September 23, 2025 | \$6,692.44 | \$6,656.92 | 5.63B  |
| September 22, 2025 | \$6,654.28 | \$6,693.75 | 5.64B  |
| September 19, 2025 | \$6,647.11 | \$6,664.36 | 9.13B  |
| September 18, 2025 | \$6,626.85 | \$6,631.96 | 5.29B  |
| September 17, 2025 | \$6,604.87 | \$6,600.35 | 5.81B  |
| September 16, 2025 | \$6,624.13 | \$6,606.76 | 5.36B  |
| September 15, 2025 | \$6,603.49 | \$6,615.28 | 5.05B  |
| September 12, 2025 | \$6,590.66 | \$6,584.29 | 4.64B  |
| September 11, 2025 | \$6,554.41 | \$6,587.47 | 5.43B  |
| September 10, 2025 | \$6,550.29 | \$6,532.04 | 5.25B  |
| September 9, 2025  | \$6,503.33 | \$6,512.61 | 4.80B  |
| September 8, 2025  | \$6,498.09 | \$6,495.15 | 5.21B  |
| September 5, 2025  | \$6,529.08 | \$6,481.50 | 5.07B  |
| September 4, 2025  | \$6,456.60 | \$6,502.08 | 4.67B  |
| September 3, 2025  | \$6,445.82 | \$6,448.26 | 4.47B  |
| September 2, 2025  | \$6,401.51 | \$6,415.54 | 4.78B  |
| August 29, 2025    | \$6,489.28 | \$6,460.26 | 4.23B  |
| August 28, 2025    | \$6,483.84 | \$6,501.86 | 4.28B  |
| August 27, 2025    | \$6,462.26 | \$6,481.40 | 4.14B  |
| August 26, 2025    | \$6,435.49 | \$6,465.94 | 4.87B  |
| August 25, 2025    | \$6,457.67 | \$6,439.32 | 4.06B  |
| August 22, 2025    | \$6,384.59 | \$6,466.91 | 5.05B  |
| August 21, 2025    | \$6,380.83 | \$6,370.17 | 4.01B  |
| August 20, 2025    | \$6,406.62 | \$6,395.78 | 4.47B  |
| August 19, 2025    | \$6,446.24 | \$6,411.37 | 4.38B  |
| August 18, 2025    | \$6,445.02 | \$6,449.15 | 4.16B  |
| August 15, 2025    | \$6,477.38 | \$6,449.80 | 4.58B  |
| August 14, 2025    | \$6,453.46 | \$6,468.54 | 4.46B  |
| August 13, 2025    | \$6,462.67 | \$6,466.58 | 5.20B  |
| August 12, 2025    | \$6,395.17 | \$6,445.76 | 5.14B  |
| August 11, 2025    | \$6,389.67 | \$6,373.45 | 4.65B  |
| August 8, 2025     | \$6,355.22 | \$6,389.45 | 4.77B  |
| August 7, 2025     | \$6,374.32 | \$6,340.00 | 5.31B  |
| August 6, 2025     | \$6,309.30 | \$6,345.06 | 5.41B  |
| August 5, 2025     | \$6,336.63 | \$6,299.19 | 5.52B  |
| August 4, 2025     | \$6,271.71 | \$6,329.94 | 4.84B  |
| August 1, 2025     | \$6,287.28 | \$6,238.01 | 5.83B  |
| July 31, 2025      | \$6,427.02 | \$6,339.39 | 6.08B  |
| July 30, 2025      | \$6,381.23 | \$6,362.90 | 5.38B  |
| July 29, 2025      | \$6,405.62 | \$6,370.86 | 5.08B  |
| July 28, 2025      | \$6,397.69 | \$6,389.77 | 4.57B  |
| July 25, 2025      | \$6,370.01 | \$6,388.64 | 4.47B  |
| July 24, 2025      | \$6,368.60 | \$6,363.35 | 5.28B  |
| July 23, 2025      | \$6,326.90 | \$6,358.91 | 5.64B  |
| July 22, 2025      | \$6,306.60 | \$6,309.62 | 5.66B  |
| July 21, 2025      | \$6,304.74 | \$6,305.60 | 5.01B  |
| July 18, 2025      | \$6,312.95 | \$6,296.79 | 5.18B  |
| July 17, 2025      | \$6,263.40 | \$6,297.36 | 5.51B  |
| July 16, 2025      | \$6,254.50 | \$6,263.70 | 5.18B  |
| July 15, 2025      | \$6,295.29 | \$6,243.76 | 5.13B  |
| July 14, 2025      | \$6,255.15 | \$6,268.56 | 4.72B  |
| July 11, 2025      | \$6,255.68 | \$6,259.75 | 4.66B  |
| July 10, 2025      | \$6,266.80 | \$6,280.46 | 5.37B  |
| July 9, 2025       | \$6,243.33 | \$6,263.26 | 4.81B  |
| July 8, 2025       | \$6,234.03 | \$6,225.52 | 5.74B  |
| July 7, 2025       | \$6,259.04 | \$6,229.98 | 5.24B  |
| July 3, 2025       | \$6,246.46 | \$6,279.35 | 3.38B  |
| July 2, 2025       | \$6,193.88 | \$6,227.42 | 5.65B  |
| July 1, 2025       | \$6,187.25 | \$6,198.01 | 6.28B  |
| June 30, 2025      | \$6,193.36 | \$6,204.95 | 5.78B  |
| June 27, 2025      | \$6,150.70 | \$6,173.07 | 7.89B  |
| June 26, 2025      | \$6,112.09 | \$6,141.02 | 5.31B  |
| June 25, 2025      | \$6,104.23 | \$6,092.16 | 5.17B  |
| June 24, 2025      | \$6,061.21 | \$6,092.18 | 5.44B  |
| June 23, 2025      | \$5,969.67 | \$6,025.17 | 5.60B  |
| June 20, 2025      | \$5,999.67 | \$5,967.84 | 7.45B  |
| June 18, 2025      | \$5,987.93 | \$5,980.87 | 5.11B  |
| June 17, 2025      | \$6,012.15 | \$5,982.72 | 4.96B  |
| June 16, 2025      | \$6,004.00 | \$6,033.11 | 5.11B  |
| June 13, 2025      | \$6,000.56 | \$5,976.97 | 5.26B  |
| June 12, 2025      | \$6,009.90 | \$6,045.26 | 4.67B  |
| June 11, 2025      | \$6,049.38 | \$6,022.24 | 5.11B  |
| June 10, 2025      | \$6,009.91 | \$6,038.81 | 4.88B  |
| June 9, 2025       | \$6,004.63 | \$6,005.88 | 4.64B  |
| June 6, 2025       | \$5,987.06 | \$6,000.36 | 4.36B  |
| June 5, 2025       | \$5,985.67 | \$5,939.30 | 5.09B  |
| June 4, 2025       | \$5,978.94 | \$5,970.81 | 4.77B  |
| June 3, 2025       | \$5,938.56 | \$5,970.37 | 5.03B  |
| June 2, 2025       | \$5,896.68 | \$5,935.94 | 4.83B  |
| May 30, 2025       | \$5,903.67 | \$5,911.69 | 6.38B  |
| May 29, 2025       | \$5,939.96 | \$5,912.17 | 4.57B  |
| May 28, 2025       | \$5,925.54 | \$5,888.55 | 4.67B  |
| May 27, 2025       | \$5,854.07 | \$5,921.54 | 5.37B  |
| May 23, 2025       | \$5,781.89 | \$5,802.82 | 4.66B  |
| May 22, 2025       | \$5,841.26 | \$5,842.01 | 5.16B  |
| May 21, 2025       | \$5,910.18 | \$5,844.61 | 5.25B  |
| May 20, 2025       | \$5,944.66 | \$5,940.46 | 4.42B  |
| May 19, 2025       | \$5,902.88 | \$5,963.60 | 4.14B  |
| May 16, 2025       | \$5,929.09 | \$5,958.38 | 4.85B  |
| May 15, 2025       | \$5,869.82 | \$5,916.93 | 4.99B  |
| May 14, 2025       | \$5,896.74 | \$5,892.58 | 5.23B  |
| May 13, 2025       | \$5,854.15 | \$5,886.55 | 5.52B  |
| May 12, 2025       | \$5,807.20 | \$5,844.19 | 6.01B  |
| May 9, 2025        | \$5,679.65 | \$5,659.91 | 4.65B  |
| May 8, 2025        | \$5,663.60 | \$5,663.94 | 5.63B  |
| May 7, 2025        | \$5,614.18 | \$5,631.28 | 4.99B  |
| May 6, 2025        | \$5,605.87 | \$5,606.91 | 4.72B  |
| May 5, 2025        | \$5,655.32 | \$5,650.38 | 4.36B  |
| May 2, 2025        | \$5,645.88 | \$5,686.67 | 4.85B  |
| May 1, 2025        | \$5,625.14 | \$5,604.14 | 4.94B  |
| April 30, 2025     | \$5,499.44 | \$5,569.06 | 5.45B  |
| April 29, 2025     | \$5,508.87 | \$5,560.83 | 4.75B  |
| April 28, 2025     | \$5,529.22 | \$5,528.75 | 4.26B  |
| April 25, 2025     | \$5,489.73 | \$5,525.21 | 4.24B  |
| April 24, 2025     | \$5,381.38 | \$5,484.77 | 4.70B  |
| April 23, 2025     | \$5,395.92 | \$5,375.86 | 5.37B  |
| April 22, 2025     | \$5,207.67 | \$5,287.76 | 4.67B  |
| April 21, 2025     | \$5,232.94 | \$5,158.20 | 4.23B  |
| April 17, 2025     | \$5,305.45 | \$5,282.70 | 4.71B  |
| April 16, 2025     | \$5,335.75 | \$5,275.70 | 4.61B  |
| April 15, 2025     | \$5,411.99 | \$5,396.63 | 4.32B  |
| April 14, 2025     | \$5,441.96 | \$5,405.97 | 5.03B  |
| April 11, 2025     | \$5,255.56 | \$5,363.36 | 5.60B  |
| April 10, 2025     | \$5,353.15 | \$5,268.05 | 6.68B  |
| April 9, 2025      | \$4,965.28 | \$5,456.90 | 9.49B  |
| April 8, 2025      | \$5,193.57 | \$4,982.77 | 7.41B  |
| April 7, 2025      | \$4,953.79 | \$5,062.25 | 8.69B  |
| April 4, 2025      | \$5,292.14 | \$5,074.08 | 8.85B  |
| April 3, 2025      | \$5,492.74 | \$5,396.52 | 7.21B  |
| April 2, 2025      | \$5,580.76 | \$5,670.97 | 4.24B  |
| April 1, 2025      | \$5,597.53 | \$5,633.07 | 4.43B  |
| March 31, 2025     | \$5,527.91 | \$5,611.85 | 5.26B  |
| March 28, 2025     | \$5,679.20 | \$5,580.94 | 4.51B  |
| March 27, 2025     | \$5,695.64 | \$5,693.31 | 4.40B  |
| March 26, 2025     | \$5,771.66 | \$5,712.20 | 4.18B  |
| March 25, 2025     | \$5,775.96 | \$5,776.65 | 4.47B  |
| March 24, 2025     | \$5,718.08 | \$5,767.57 | 4.52B  |
| March 21, 2025     | \$5,630.73 | \$5,667.56 | 9.37B  |
| March 20, 2025     | \$5,646.92 | \$5,662.89 | 4.68B  |
| March 19, 2025     | \$5,632.37 | \$5,675.29 | 4.66B  |
| March 18, 2025     | \$5,654.53 | \$5,614.66 | 4.67B  |
| March 17, 2025     | \$5,635.60 | \$5,675.12 | 5.03B  |
| March 14, 2025     | \$5,563.85 | \$5,638.94 | 4.86B  |
| March 13, 2025     | \$5,594.45 | \$5,521.52 | 5.02B  |
| March 12, 2025     | \$5,624.84 | \$5,599.30 | 5.22B  |
| March 11, 2025     | \$5,603.65 | \$5,572.07 | 6.22B  |
| March 10, 2025     | \$5,705.37 | \$5,614.56 | 6.41B  |
| March 7, 2025      | \$5,726.01 | \$5,770.20 | 5.71B  |
| March 6, 2025      | \$5,785.87 | \$5,738.52 | 5.17B  |
| March 5, 2025      | \$5,781.36 | \$5,842.63 | 5.29B  |
| March 4, 2025      | \$5,811.98 | \$5,778.15 | 6.14B  |
| March 3, 2025      | \$5,968.33 | \$5,849.72 | 5.61B  |
| February 28, 2025  | \$5,856.74 | \$5,954.50 | 6.44B  |
| February 27, 2025  | \$5,981.88 | \$5,861.57 | 5.06B  |
| February 26, 2025  | \$5,970.87 | \$5,956.06 | 4.87B  |
| February 25, 2025  | \$5,982.73 | \$5,955.25 | 5.37B  |
| February 24, 2025  | \$6,026.69 | \$5,983.25 | 4.99B  |
| February 21, 2025  | \$6,114.10 | \$6,013.13 | 5.43B  |
| February 20, 2025  | \$6,134.50 | \$6,117.52 | 4.81B  |
| February 19, 2025  | \$6,117.76 | \$6,144.15 | 4.56B  |
| February 18, 2025  | \$6,121.60 | \$6,129.58 | 4.68B  |
| February 14, 2025  | \$6,115.52 | \$6,114.63 | 4.34B  |
| February 13, 2025  | \$6,060.59 | \$6,115.07 | 4.76B  |
| February 12, 2025  | \$6,025.08 | \$6,051.97 | 4.63B  |
| February 11, 2025  | \$6,049.32 | \$6,068.50 | 4.32B  |
| February 10, 2025  | \$6,046.40 | \$6,066.44 | 4.46B  |
| February 7, 2025   | \$6,083.13 | \$6,025.99 | 4.77B  |
| February 6, 2025   | \$6,072.22 | \$6,083.57 | 4.85B  |
| February 5, 2025   | \$6,020.45 | \$6,061.48 | 4.76B  |
| February 4, 2025   | \$5,998.14 | \$6,037.88 | 4.41B  |
| February 3, 2025   | \$5,969.65 | \$5,994.57 | 4.80B  |
| January 31, 2025   | \$6,096.79 | \$6,040.53 | 4.84B  |
| January 30, 2025   | \$6,050.75 | \$6,071.17 | 4.63B  |
| January 29, 2025   | \$6,057.70 | \$6,039.31 | 4.12B  |
| January 28, 2025   | \$6,026.97 | \$6,067.70 | 4.47B  |
| January 27, 2025   | \$5,969.04 | \$6,012.28 | 5.20B  |
| January 24, 2025   | \$6,121.43 | \$6,101.24 | 4.21B  |
| January 23, 2025   | \$6,076.32 | \$6,118.71 | 4.43B  |
| January 22, 2025   | \$6,081.39 | \$6,086.37 | 4.32B  |
| January 21, 2025   | \$6,014.12 | \$6,049.24 | 4.70B  |
| January 17, 2025   | \$5,995.40 | \$5,996.66 | 4.37B  |
| January 16, 2025   | \$5,963.61 | \$5,937.34 | 4.29B  |
| January 15, 2025   | \$5,905.21 | \$5,949.91 | 4.54B  |
| January 14, 2025   | \$5,859.27 | \$5,842.91 | 4.14B  |
| January 13, 2025   | \$5,782.02 | \$5,836.22 | 4.42B  |
| January 10, 2025   | \$5,890.35 | \$5,827.04 | 4.75B  |
| January 8, 2025    | \$5,910.66 | \$5,918.25 | 4.44B  |
| January 7, 2025    | \$5,993.26 | \$5,909.03 | 4.52B  |
| January 6, 2025    | \$5,982.81 | \$5,975.38 | 4.94B  |
| January 3, 2025    | \$5,891.07 | \$5,942.47 | 3.67B  |
| January 2, 2025    | \$5,903.26 | \$5,868.55 | 3.62B  |
