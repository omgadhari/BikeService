# Power BI dashboard for Machine Love Garage

## 1. Connect Power BI Desktop to MySQL
1. Install **MySQL Connector/NET** (Oracle, free). Power BI needs it to talk to MySQL. Restart Power BI afterwards.
2. In Power BI Desktop: **Home > Get data > MySQL database**.
3. Server: `localhost` (or your server's IP; add `:3306` only if the port is different). Database: `bike_service`.
4. Choose **Database** credentials, user `powerbi`, and the `POWERBI_PASSWORD` in `config.py` (default `PowerBI@2026`).
5. Tick these tables/views and click **Load**:
   - `vw_bookings` (main data, one row per booking)
   - `vw_daily_summary`
   - `vw_service_summary`
   - `services`

Use **Import** mode. It is fast and works for a small garage database. Click **Refresh** to pull new bookings.

## 2. Make a date table (needed for time charts)
**Modeling > New table**, then paste:

```DAX
Calendar = CALENDAR(DATE(2026,1,1), DATE(2027,12,31))
```

Add columns: `Month = FORMAT([Date],"MMM YYYY")`, `MonthNo = YEAR([Date])*100+MONTH([Date])`, `Weekday = FORMAT([Date],"ddd")`.
Select `Month`, then **Sort by column > MonthNo**.
In **Model view**, drag `Calendar[Date]` onto `vw_bookings[service_date]` to relate them.

## 3. Measures (Modeling > New measure)
```DAX
Total Bookings = COUNTROWS(vw_bookings)

Revenue = SUM(vw_bookings[revenue])

Delivered Bookings = CALCULATE([Total Bookings], vw_bookings[status] = "Delivered")

Cancelled Bookings = CALCULATE([Total Bookings], vw_bookings[status] = "Cancelled")

Cancellation Rate = DIVIDE([Cancelled Bookings], [Total Bookings])

Avg Ticket = DIVIDE([Revenue], [Delivered Bookings])

Open Jobs = CALCULATE([Total Bookings],
    vw_bookings[status] IN {"Pending","In progress","Ready"})

Revenue Last Month = CALCULATE([Revenue], DATEADD('Calendar'[Date], -1, MONTH))

Revenue MoM % = DIVIDE([Revenue] - [Revenue Last Month], [Revenue Last Month])
```

## 4. Suggested report page
| Visual | Fields |
|---|---|
| Cards (top row) | Revenue, Total Bookings, Avg Ticket, Cancellation Rate, Open Jobs |
| Line chart | X: `Calendar[Month]`, Y: Revenue |
| Bar chart | Y: `service_name`, X: Total Bookings |
| Donut | Legend: `status`, Values: Total Bookings |
| Column chart | X: `bike_model` (Top N = 10 by Total Bookings) |
| Table | `booked_date`, `customer_name`, `bike_model`, `service_name`, `status` |
| Slicers | Month, `service_name`, `status` |

Tip: the **Top N** filter is in the Filters pane for the bike model visual.

## 5. Test data
Run `python seed_demo_data.py` to add 300 fake bookings so the charts have something to show. Remove them later with `DELETE FROM bookings WHERE name LIKE 'Demo %';`.

## 6. Sharing
- Power BI Desktop files (.pbix) can be emailed or kept on a shared drive.
- To publish online and auto-refresh from your own MySQL server you need the **On-premises data gateway** and a Power BI Pro licence.
