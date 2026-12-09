# data.metro

The stations of the Paris Metro.

`data.metro=_read_csv(_metro_fname, dtype=_metro_dtype)`

A dataset with information on all 321 Paris Metro stations as of December 2026. Each record represents a
station, describing which Metro lines are serviced by the station, which other connections are
available, and annual passenger volumes. Basic location information is provided for each station in
terms where they reside on a municipal level, and, through latitude/longitude coordinates.

The system has 16 lines (numbered from 1 to 14, with two additional lines: 3bis and 7bis) and covers
over 200 kilometers of track. The Metro runs on standard gauge tracks (1,435 mm) and operates using
a variety of rolling stock, including rubber-tired trains and steel-wheeled trains (which are far
more common).

The Metro is operated by the RATP, which also operates other transit systems in the region,
including buses, trams, and the RER. The RER is an important component of the region's transit
infrastructure, and several RER stations have connectivity with the Metro. This integration allows
passengers to transfer between those two systems seamlessly. The Metro also has connections to the
Transilien rail network, tramway stations, several major train stations (e.g., Gare du Nord, Gare de
l'Est, etc.), and many bus lines.

Most stations have no caption and no connections to the RER, tramway or Transilien lines, so [metro](data.metro.md#great_tables.data.metro)
has many missing values, for [`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing). The passenger counts
suit [`fmt_integer()`](GT.fmt_integer.md#great_tables.GT.fmt_integer) (or
[`fmt_number()`](GT.fmt_number.md#great_tables.GT.fmt_number) with `compact=True`), and the package has SVG logos
for the Metro, RER, tramway and Transilien lines (in `great_tables/data/metro_images`), which
[`fmt_image()`](GT.fmt_image.md#great_tables.GT.fmt_image) can show for the comma-separated lines in `lines` and
in the RER, tramway and Transilien connection columns.

Imported from `great_tables.data`, [metro](data.metro.md#great_tables.data.metro) is a Pandas DataFrame (or a Polars one, if Pandas isn't
installed), and `data.pl.metro` gives it as a Polars DataFrame, as does
[`load_dataset()`](load_dataset.md#great_tables.load_dataset) with `tbl_type="polars"`. The examples gallery makes
a table from it in [The Busiest Stations of the Paris
Métro](../examples/engineering/paris-metro/index.md). The [*Working with
Datasets*](../user-guide/datasets.md) page of the **User Guide** has more on getting the datasets.

## Details

This is a dataset with 321 rows and 11 columns.

* `name`: The name of the station.
* `caption`: In some cases, a station will have a caption that might describe a nearby place of
  interest. This is missing if there isn't a caption for the station name.
* `lines`: All Metro lines associated with the station. This is a string-based, comma-separated
  series of line names.
* `connect_rer`: Station connections with the RER. The RER system has five lines (A, B, C, D, and E)
  with 257 stations and several interchanges with the Metro.
* `connect_tramway`: Connections with tramway lines. This system has fifteen lines in operation (T1,
  T2, T3a, T3b, T4, T5, T6, T7, T8, T9, T10, T11, T12, T13, and T14) with 275 stations.
* `connect_transilien`: Connections with Transilien lines. This system has nine lines in operation
  (H, J, K, L, N, P, R, U, and V).
* `connect_other`: Other connections with transportation infrastructure such as regional, intercity,
  night, and high-speed trains (typically at railway stations), a funicular, a cable car, and an
  airport shuttle.
* `latitude`, `longitude`: The location of the station, given as latitude and longitude values in
  decimal degrees.
* `location`: The arrondissement of Paris or municipality in which the station resides. For some
  stations located at borders, the grouping of locations will be presented as a comma-separated
  series.
* `passengers`: The total number of Metro station entries during 2021, the last year that the RATP
  published them for. The stations that opened after 2021 (on the extensions of lines 4, 11, 12,
  and 14) don't have this data, thus they show as missing values.

## Preview

Here is the dataset as an interactive table. Each column has its dtype and a profile of its values,
and the rows can be sorted, searched, and filtered by any column.

*\[Rich HTML output --- view on the documentation site\]*
