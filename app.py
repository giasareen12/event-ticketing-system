from flask import Flask, render_template, request, redirect, url_for, flash
import psycopg2
from psycopg2 import pool
from psycopg2.extensions import ISOLATION_LEVEL_READ_COMMITTED, ISOLATION_LEVEL_SERIALIZABLE
from datetime import datetime
import re

app = Flask(__name__)
app.secret_key = 'your_secret_key_here_change_this'

# Database connection pool
db_pool = None


def init_db_pool():
    """initialize database connection pool"""
    global db_pool
    try:
        db_pool = psycopg2.pool.SimpleConnectionPool(
            1, 20,
            host='localhost',
            database='event_ticketing',
            user='giasareen',
            password='newpassword123',
            port=5432
        )
        print("✅ Database pool created successfully")
    except Exception as e:
        print(f"❌ Error creating database pool: {e}")


def get_db_connection():
    """get a connection from the pool"""
    if db_pool:
        return db_pool.getconn()
    return None


def return_db_connection(conn):
    """return a connection to the pool"""
    if db_pool and conn:
        db_pool.putconn(conn)


def sanitize_string(input_string, max_length=200):
    """sanitize string input to prevent SQL injection"""
    if not input_string:
        return None

    #strip whitespace
    cleaned = input_string.strip()

    #check length
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length]

    #remove any SQL injection attempts
    dangerous_patterns = [';--', 'DROP TABLE', 'DELETE FROM', 'INSERT INTO', 'UPDATE ', '/*', '*/', 'xp_', 'sp_']
    cleaned_upper = cleaned.upper()
    for pattern in dangerous_patterns:
        if pattern in cleaned_upper:
            return None  #reject suspicious input

    return cleaned


def validate_integer(value, min_val=None, max_val=None):
    try:
        int_val = int(value)
        if min_val is not None and int_val < min_val:
            return None
        if max_val is not None and int_val > max_val:
            return None
        return int_val
    except (ValueError, TypeError):
        return None


def validate_decimal(value, min_val=None):
    try:
        float_val = float(value)
        if min_val is not None and float_val < min_val:
            return None
        return float_val
    except (ValueError, TypeError):
        return None


def validate_date(date_string):
    if not date_string:
        return None

    #check format with regex
    if not re.match(r'^\d{4}-\d{2}-\d{2}$', date_string):
        return None

    try:
        datetime.strptime(date_string, '%Y-%m-%d')
        return date_string
    except ValueError:
        return None


def validate_time(time_string):
    if not time_string:
        return None

    if not re.match(r'^\d{2}:\d{2}$', time_string):
        return None

    try:
        datetime.strptime(time_string, '%H:%M')
        return time_string
    except ValueError:
        return None


#homepage
@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')


#crud for events

@app.route('/events')
def events_list():
    """display all events (Read operation)    """
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        #PARAMETERIZED QUERY - primary SQL Injection defense
        #uses %s placeholders, psycopg2 handles escaping
        query = """
                SELECT e.event_id, \
                       e.event_name, \
                       e.event_date, \
                       e.event_time,
                       v.venue_name, \
                       c.category_name, \
                       e.tickets_sold, \
                       e.total_capacity,
                       e.base_price, \
                       e.status
                FROM Events e
                         JOIN Venues v ON e.venue_id = v.venue_id
                         JOIN Categories c ON e.category_id = c.category_id
                ORDER BY e.event_date \
                """
        cursor.execute(query)
        events = cursor.fetchall()
        cursor.close()

        return render_template('events.html', events=events)
    except Exception as e:
        flash(f'Error loading events: {e}', 'error')
        return render_template('events.html', events=[])
    finally:
        if conn:
            return_db_connection(conn)


@app.route('/events/new', methods=['GET', 'POST'])
def event_new():
    """create a new event (Create operation)"""
    conn = None

    if request.method == 'POST':
        try:
            conn = get_db_connection()

            #SET ISOLATION LEVEL for this transaction
            conn.set_isolation_level(ISOLATION_LEVEL_READ_COMMITTED)

            cursor = conn.cursor()

            #INPUT VALIDATION
            event_name = sanitize_string(request.form.get('event_name'), max_length=200)
            description = sanitize_string(request.form.get('description'), max_length=1000)
            event_date = validate_date(request.form.get('event_date'))
            event_time = validate_time(request.form.get('event_time'))
            duration = validate_integer(request.form.get('duration_minutes'), min_val=1, max_val=1440)
            venue_id = validate_integer(request.form.get('venue_id'), min_val=1)
            category_id = validate_integer(request.form.get('category_id'), min_val=1)
            total_capacity = validate_integer(request.form.get('total_capacity'), min_val=1, max_val=1000000)
            base_price = validate_decimal(request.form.get('base_price'), min_val=0)
            status = request.form.get('status')
            promoter_id = validate_integer(request.form.get('promoter_id'), min_val=1)

            #validate required fields
            if not event_name:
                flash('Invalid event name', 'error')
                raise ValueError('Invalid event name')
            if not event_date or not event_time:
                flash('Invalid date or time', 'error')
                raise ValueError('Invalid date or time')
            if not venue_id or not category_id:
                flash('Invalid venue or category', 'error')
                raise ValueError('Invalid venue or category')
            if not total_capacity or not base_price:
                flash('Invalid capacity or price', 'error')
                raise ValueError('Invalid capacity or price')
            if status not in ['upcoming', 'ongoing', 'completed', 'cancelled']:
                flash('Invalid status', 'error')
                raise ValueError('Invalid status')

            #BEGIN TRANSACTION
            #insert event - PARAMETERIZED QUERY prevents SQL injection
            insert_query = """
                           INSERT INTO Events (event_name, description, event_date, event_time,
                                               duration_minutes, venue_id, category_id, total_capacity,
                                               base_price, status)
                           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING event_id \
                           """
            #%s placeholders are replaced safely by psycopg2
            cursor.execute(insert_query, (event_name, description, event_date, event_time,
                                          duration, venue_id, category_id, total_capacity,
                                          base_price, status))
            event_id = cursor.fetchone()[0]

            #insert event promoter (supporting table)
            if promoter_id:
                cursor.execute(
                    "INSERT INTO EventPromoters (event_id, promoter_id) VALUES (%s, %s)",
                    (event_id, promoter_id)
                )

            #COMMIT TRANSACTION - both inserts succeed or both fail
            conn.commit()
            cursor.close()
            flash(f'Event "{event_name}" created successfully!', 'success')
            return redirect(url_for('events_list'))

        except Exception as e:
            #ROLLBACK TRANSACTION on any error
            if conn:
                conn.rollback()
            flash(f'Error creating event: {e}', 'error')
        finally:
            if conn:
                return_db_connection(conn)

    #GET request - show form with dynamic dropdowns
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT venue_id, venue_name, city FROM Venues ORDER BY venue_name")
        venues = cursor.fetchall()

        cursor.execute("SELECT category_id, category_name FROM Categories ORDER BY category_name")
        categories = cursor.fetchall()

        cursor.execute("SELECT promoter_id, company_name FROM Promoters ORDER BY company_name")
        promoters = cursor.fetchall()

        cursor.close()

        return render_template('event_form.html',
                               venues=venues,
                               categories=categories,
                               promoters=promoters,
                               event=None)
    except Exception as e:
        flash(f'Error loading form data: {e}', 'error')
        return redirect(url_for('events_list'))
    finally:
        if conn:
            return_db_connection(conn)


@app.route('/events/edit/<int:event_id>', methods=['GET', 'POST'])
def event_edit(event_id):
    """edit an existing event (update operation)    """
    conn = None

    if request.method == 'POST':
        try:
            conn = get_db_connection()
            conn.set_isolation_level(ISOLATION_LEVEL_READ_COMMITTED)
            cursor = conn.cursor()

            #INPUT VALIDATION
            event_name = sanitize_string(request.form.get('event_name'), max_length=200)
            description = sanitize_string(request.form.get('description'), max_length=1000)
            event_date = validate_date(request.form.get('event_date'))
            event_time = validate_time(request.form.get('event_time'))
            duration = validate_integer(request.form.get('duration_minutes'), min_val=1, max_val=1440)
            venue_id = validate_integer(request.form.get('venue_id'), min_val=1)
            category_id = validate_integer(request.form.get('category_id'), min_val=1)
            total_capacity = validate_integer(request.form.get('total_capacity'), min_val=1, max_val=1000000)
            base_price = validate_decimal(request.form.get('base_price'), min_val=0)
            status = request.form.get('status')
            promoter_id = validate_integer(request.form.get('promoter_id'), min_val=1)

            if not event_name or not event_date or not event_time:
                flash('Invalid input data', 'error')
                raise ValueError('Invalid input')
            if not venue_id or not category_id or not total_capacity or base_price is None:
                flash('Invalid input data', 'error')
                raise ValueError('Invalid input')
            if status not in ['upcoming', 'ongoing', 'completed', 'cancelled']:
                flash('Invalid status', 'error')
                raise ValueError('Invalid status')

            # BEGIN TRANSACTION
            update_query = """
                           UPDATE Events
                           SET event_name=%s, \
                               description=%s, \
                               event_date=%s, \
                               event_time=%s,
                               duration_minutes=%s, \
                               venue_id=%s, \
                               category_id=%s,
                               total_capacity=%s, \
                               base_price=%s, \
                               status=%s
                           WHERE event_id = %s \
                           """
            cursor.execute(update_query, (event_name, description, event_date, event_time,
                                          duration, venue_id, category_id, total_capacity,
                                          base_price, status, event_id))

            #update promoter - delete old and insert new
            cursor.execute("DELETE FROM EventPromoters WHERE event_id=%s", (event_id,))
            if promoter_id:
                cursor.execute(
                    "INSERT INTO EventPromoters (event_id, promoter_id) VALUES (%s, %s)",
                    (event_id, promoter_id)
                )

            #COMMIT TRANSACTION
            conn.commit()
            cursor.close()
            flash(f'Event "{event_name}" updated successfully!', 'success')
            return redirect(url_for('events_list'))

        except Exception as e:
            if conn:
                conn.rollback()
            flash(f'Error updating event: {e}', 'error')
        finally:
            if conn:
                return_db_connection(conn)

    #GET request - show form with current event data
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        #get current event data - uses PRIMARY KEY index on event_id
        cursor.execute("""
                       SELECT event_id,
                              event_name,
                              description,
                              event_date,
                              event_time,
                              duration_minutes,
                              venue_id,
                              category_id,
                              total_capacity,
                              tickets_sold,
                              base_price,
                              status
                       FROM Events
                       WHERE event_id = %s
                       """, (event_id,))
        event = cursor.fetchone()

        if not event:
            flash('Event not found', 'error')
            return redirect(url_for('events_list'))

        cursor.execute("""
                       SELECT promoter_id
                       FROM EventPromoters
                       WHERE event_id = %s
                       """, (event_id,))
        result = cursor.fetchone()
        current_promoters = [result[0]] if result else []

        cursor.execute("SELECT venue_id, venue_name, city FROM Venues ORDER BY venue_name")
        venues = cursor.fetchall()

        cursor.execute("SELECT category_id, category_name FROM Categories ORDER BY category_name")
        categories = cursor.fetchall()

        cursor.execute("SELECT promoter_id, company_name FROM Promoters ORDER BY company_name")
        promoters = cursor.fetchall()

        cursor.close()

        return render_template('event_form.html',
                               event=event,
                               current_promoters=current_promoters,
                               venues=venues,
                               categories=categories,
                               promoters=promoters)
    except Exception as e:
        flash(f'Error loading event: {e}', 'error')
        return redirect(url_for('events_list'))
    finally:
        if conn:
            return_db_connection(conn)


@app.route('/events/delete/<int:event_id>', methods=['POST'])
def event_delete(event_id):
    """delete an event (delete operation)    """
    conn = None
    try:
        conn = get_db_connection()
        conn.set_isolation_level(ISOLATION_LEVEL_READ_COMMITTED)
        cursor = conn.cursor()

        #get event name before deleting
        cursor.execute("SELECT event_name FROM Events WHERE event_id=%s", (event_id,))
        result = cursor.fetchone()
        event_name = result[0] if result else "Unknown"

        #delete event - CASCADE handles related tables
        cursor.execute("DELETE FROM Events WHERE event_id=%s", (event_id,))
        conn.commit()
        cursor.close()

        flash(f'Event "{event_name}" deleted successfully!', 'success')
    except Exception as e:
        if conn:
            conn.rollback()
        flash(f'Error deleting event: {e}', 'error')
    finally:
        if conn:
            return_db_connection(conn)

    return redirect(url_for('events_list'))


#report + filetrs
@app.route('/report', methods=['GET', 'POST'])
def report():

    conn = None
    events = []
    stats = {}
    filters_applied = False

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        #get filter options from database (for dropdowns)
        cursor.execute("SELECT venue_id, venue_name FROM Venues ORDER BY venue_name")
        venues = cursor.fetchall()

        cursor.execute("SELECT category_id, category_name FROM Categories ORDER BY category_name")
        categories = cursor.fetchall()

        if request.method == 'POST':
            filters_applied = True

            #INPUT VALIDATION for filter values
            start_date = validate_date(request.form.get('start_date'))
            end_date = validate_date(request.form.get('end_date'))
            venue_id = validate_integer(request.form.get('venue_id'))
            category_id = validate_integer(request.form.get('category_id'))
            status = request.form.get('status')

            if status and status not in ['upcoming', 'ongoing', 'completed', 'cancelled', '']:
                status = None

            #prevents SQL injection even with dynamic WHERE clauses
            query = """
                    SELECT e.event_id, \
                           e.event_name, \
                           e.event_date, \
                           e.event_time,
                           v.venue_name, \
                           c.category_name, \
                           e.tickets_sold, \
                           e.total_capacity,
                           e.base_price, \
                           e.status,
                           (e.tickets_sold * e.base_price) as revenue,
                           CASE
                               WHEN e.total_capacity > 0
                                   THEN ROUND((e.tickets_sold::numeric / e.total_capacity::numeric * 100), 2)
                               ELSE 0
                               END                         as capacity_utilization
                    FROM Events e
                             JOIN Venues v ON e.venue_id = v.venue_id
                             JOIN Categories c ON e.category_id = c.category_id
                    WHERE 1 = 1 \
                    """
            params = []

            if start_date:
                query += " AND e.event_date >= %s"
                params.append(start_date)

            if end_date:
                query += " AND e.event_date <= %s"
                params.append(end_date)

            if venue_id:
                query += " AND e.venue_id = %s"
                params.append(venue_id)

            if category_id:
                query += " AND e.category_id = %s"
                params.append(category_id)

            if status:
                query += " AND e.status = %s"
                params.append(status)

            query += " ORDER BY e.event_date"

            cursor.execute(query, params)
            events = cursor.fetchall()

            if events:
                stats_query = """
                              SELECT COUNT(*)                                        as total_events, \
                                     COALESCE(AVG(e.base_price), 0)                  as avg_price, \
                                     COALESCE(AVG(e.tickets_sold), 0)                as avg_tickets_sold, \
                                     COALESCE(SUM(e.tickets_sold * e.base_price), 0) as total_revenue, \
                                     COALESCE(AVG( \
                                                      CASE \
                                                          WHEN e.total_capacity > 0 \
                                                              THEN (e.tickets_sold::numeric / e.total_capacity::numeric * 100) \
                                                          ELSE 0 \
                                                          END \
                                              ), 0)                                  as avg_capacity_utilization
                              FROM Events e
                              WHERE 1 = 1 \
                              """
                stats_query += query[query.index('AND'):query.index('ORDER BY')]
                cursor.execute(stats_query, params)
                stats_row = cursor.fetchone()

                stats = {
                    'total_events': stats_row[0],
                    'avg_price': round(stats_row[1], 2),
                    'avg_tickets_sold': round(stats_row[2], 2),
                    'total_revenue': round(stats_row[3], 2),
                    'avg_capacity_utilization': round(stats_row[4], 2)
                }

        cursor.close()

        return render_template('report.html',
                               venues=venues,
                               categories=categories,
                               events=events,
                               stats=stats,
                               filters_applied=filters_applied)

    except Exception as e:
        flash(f'Error generating report: {e}', 'error')
        return render_template('report.html',
                               venues=[],
                               categories=[],
                               events=[],
                               stats={},
                               filters_applied=False)
    finally:
        if conn:
            return_db_connection(conn)


#run

if __name__ == '__main__':
    init_db_pool()
    app.run(debug=True,  port=5000)