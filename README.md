# Sales Database with Data Insights Agent

A comprehensive sales database system with PostgreSQL, including sample data and analytics-ready schema. This project provides a complete database setup with customers, products, orders, and employees tables, along with 300+ sample records for testing and development.

## 📋 Prerequisites

Before you begin, ensure you have the following installed on your local machine:

1. **Docker Desktop** 
   - [Download for Windows](https://docs.docker.com/desktop/install/windows-install/)
   - [Download for Mac](https://docs.docker.com/desktop/install/mac-install/)
   - [Download for Linux](https://docs.docker.com/desktop/install/linux-install/)

2. **Git** (to clone this repository)
   - [Download Git](https://git-scm.com/downloads)

## 🚀 Quick Start

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/data-insights-agent.git
cd data-insights-agent
```

### Step 2: Set Up Environment Variables (Optional)

If you want to use custom credentials, create a `.env` file:

```bash
cp .env.example .env
```

Edit `.env` if you want to change the default credentials. Default values are:
- PostgreSQL Username: `postgres`
- PostgreSQL Password: `postgres123`
- Database Name: `salesdb`
- pgAdmin Email: `admin@admin.com`
- pgAdmin Password: `admin123`

### Step 3: Start All Services (Database + API)

```bash
docker compose up -d
```

This command will:
- Download PostgreSQL and pgAdmin images (first time only)
- Build the FastAPI application image
- Create and start all containers (PostgreSQL, pgAdmin, API)
- Set up the database with the specified credentials

Wait about 30-60 seconds for all services to be fully ready.

### Step 4: Verify Services are Running

```bash
docker compose ps
```

You should see all services running:
- `sales_postgres_db` - Status: healthy
- `sales_pgadmin` - Status: running
- `sales_api` - Status: running

## 📊 Loading the Database Schema and Data

### Option 1: Load All Scripts at Once (Recommended)

Run this command to load all tables and data:

```bash
# Linux/Mac
for file in sql/*.sql; do
  docker exec -i sales_postgres_db psql -U postgres -d salesdb < "$file"
  echo "Loaded: $file"
done

# Windows PowerShell
Get-ChildItem sql\*.sql | ForEach-Object {
  Get-Content $_.FullName | docker exec -i sales_postgres_db psql -U postgres -d salesdb
  Write-Host "Loaded: $_"
}
```

### Option 2: Load Scripts Individually

Load each script in order:

```bash
# Create tables
docker exec -i sales_postgres_db psql -U postgres -d salesdb < sql/01_create_customers.sql
docker exec -i sales_postgres_db psql -U postgres -d salesdb < sql/02_create_employees.sql
docker exec -i sales_postgres_db psql -U postgres -d salesdb < sql/03_create_products.sql
docker exec -i sales_postgres_db psql -U postgres -d salesdb < sql/04_create_orders.sql
docker exec -i sales_postgres_db psql -U postgres -d salesdb < sql/05_create_order_items.sql

# Insert sample data
docker exec -i sales_postgres_db psql -U postgres -d salesdb < sql/06_insert_customers.sql
docker exec -i sales_postgres_db psql -U postgres -d salesdb < sql/07_insert_employees.sql
docker exec -i sales_postgres_db psql -U postgres -d salesdb < sql/08_insert_products.sql
docker exec -i sales_postgres_db psql -U postgres -d salesdb < sql/09_insert_orders.sql
docker exec -i sales_postgres_db psql -U postgres -d salesdb < sql/10_insert_order_items.sql
```

## 🚀 Accessing the FastAPI Application

### API Documentation
Once the services are running, you can access:
- **Swagger UI (Interactive API Docs)**: http://localhost:8000/docs
- **ReDoc (Alternative API Docs)**: http://localhost:8000/redoc
- **API Base URL**: http://localhost:8000/api

### Available API Endpoints
- **Customers**: `/api/customers` - Full CRUD operations
- **Products**: `/api/products` - Product management and inventory
- **Orders**: `/api/orders` - Order processing with automatic stock management
- **Employees**: `/api/employees` - Employee management with hierarchy
- **Analytics**: `/api/analytics` - Sales reports and insights

### Testing the API
You can test the API using:
1. **Swagger UI** - Interactive documentation with "Try it out" feature
2. **curl** - Command line testing
3. **Postman** - API testing tool

Example API call:
```bash
# Get all customers
curl http://localhost:8000/api/customers

# Get sales summary
curl http://localhost:8000/api/analytics/sales-summary
```

## 🖥️ Accessing pgAdmin (Database GUI)

### Step 1: Open pgAdmin in Browser

Navigate to: http://localhost:5050

### Step 2: Login to pgAdmin

Use these credentials:
- **Email**: `admin@admin.com`
- **Password**: `admin123`

### Step 3: Connect to PostgreSQL Database

1. Right-click on "Servers" in the left panel
2. Select "Register" → "Server..."
3. Fill in the connection details:

**General Tab:**
- Name: `Sales Database` (or any name you prefer)

**Connection Tab:**
- Host name/address: `sales_postgres_db`
- Port: `5432`
- Maintenance database: `salesdb`
- Username: `postgres`
- Password: `postgres123`
- Save password: ✓ (check this box)

4. Click "Save"

### Step 4: Explore the Database

Once connected, you can:
1. Expand: Servers → Sales Database → Databases → salesdb → Schemas → public → Tables
2. View all 5 tables: customers, employees, products, orders, order_items
3. Right-click any table → "View/Edit Data" → "All Rows" to see the data
4. Use the Query Tool to run SQL queries

## 📁 Database Schema

The database includes 5 interconnected tables:

### Tables Overview:
- **customers** (50 records) - Customer information with credit limits and types
- **employees** (15 records) - Sales staff with hierarchical management structure
- **products** (40 records) - Product catalog across multiple categories
- **orders** (60 records) - Sales orders with various statuses
- **order_items** (150+ records) - Order line items with pricing details

## Common Commands

### Start services
```bash
docker compose up -d
```

### Stop services
```bash
docker compose down
```

### Stop and remove all data
```bash
docker compose down -v
```

### View logs
```bash
docker compose logs -f postgres
docker compose logs -f pgadmin
docker compose logs -f api
```

### Access PostgreSQL CLI
```bash
docker exec -it sales_postgres_db psql -U postgres -d salesdb
```

### Check database tables
```bash
docker exec sales_postgres_db psql -U postgres -d salesdb -c "\dt"
```

## Troubleshooting

### Issue: Cannot connect to PostgreSQL from pgAdmin

**Solution**: Try using `host.docker.internal` instead of `sales_postgres_db` as the hostname.

### Issue: API cannot connect to database

**Solution**: 
- If running API inside Docker, use `postgres` as the host
- If running API locally, use `localhost` as the host
- Check that PostgreSQL container is healthy: `docker compose ps`

### Issue: Port 5432, 5050, or 8000 already in use

**Solution**: Either stop the conflicting service or change the port in `.env` file:
```bash
POSTGRES_PORT=5433
PGADMIN_PORT=5051
API_PORT=8001
```

### Issue: Permission denied errors

**Solution**: Make sure Docker Desktop is running and you have proper permissions.

### Issue: Services not starting

**Solution**: Check Docker logs:
```bash
docker compose logs
```
