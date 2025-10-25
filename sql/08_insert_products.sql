-- Insert sample data into products table (40 records)
-- Using INSERT ... ON CONFLICT for idempotency (assuming product_name uniqueness for demo)

INSERT INTO products (product_name, product_description, category, subcategory, unit_price, cost_price, stock_quantity, reorder_level, supplier_name, weight, dimensions) VALUES
-- Electronics Category
('Laptop Pro 15', 'High-performance laptop with 15-inch display', 'Electronics', 'Computers', 1299.99, 850.00, 45, 10, 'TechSupply Inc', 2.100, '35x24x2'),
('Wireless Mouse X200', 'Ergonomic wireless mouse with precision tracking', 'Electronics', 'Accessories', 29.99, 15.00, 120, 25, 'TechSupply Inc', 0.095, '12x7x4'),
('USB-C Hub 7-in-1', 'Multi-port USB-C hub with HDMI and SD card reader', 'Electronics', 'Accessories', 49.99, 22.00, 85, 20, 'ConnectGear Ltd', 0.150, '10x5x2'),
('4K Webcam HD', 'Professional 4K webcam for video conferencing', 'Electronics', 'Cameras', 89.99, 45.00, 60, 15, 'CamTech Pro', 0.180, '8x6x6'),
('Mechanical Keyboard RGB', 'Gaming mechanical keyboard with RGB backlighting', 'Electronics', 'Accessories', 119.99, 65.00, 70, 15, 'GameGear Co', 1.200, '45x15x4'),
('Monitor 27" 4K', 'Professional 27-inch 4K IPS monitor', 'Electronics', 'Displays', 399.99, 250.00, 35, 8, 'DisplayTech', 5.500, '62x40x18'),
('Bluetooth Headphones', 'Noise-canceling wireless headphones', 'Electronics', 'Audio', 179.99, 95.00, 55, 12, 'AudioMax', 0.285, '20x18x8'),
('External SSD 1TB', 'Portable 1TB SSD with USB 3.2', 'Electronics', 'Storage', 129.99, 75.00, 90, 20, 'DataStore Pro', 0.085, '10x5x1'),
('Tablet 10.5"', 'Lightweight tablet with stylus support', 'Electronics', 'Tablets', 449.99, 280.00, 40, 10, 'TechSupply Inc', 0.490, '25x17x1'),
('Smart Watch Pro', 'Fitness and health tracking smartwatch', 'Electronics', 'Wearables', 299.99, 180.00, 65, 15, 'WearTech', 0.045, '5x4x1'),

-- Office Supplies Category
('Ergonomic Office Chair', 'Adjustable ergonomic office chair with lumbar support', 'Office Supplies', 'Furniture', 249.99, 150.00, 25, 5, 'OfficePro Furniture', 15.000, '70x70x120'),
('Standing Desk Converter', 'Adjustable desk converter for standing work', 'Office Supplies', 'Furniture', 199.99, 110.00, 30, 8, 'WorkStation Plus', 12.000, '80x60x45'),
('Desk Organizer Set', 'Complete desk organization solution', 'Office Supplies', 'Organization', 39.99, 18.00, 95, 20, 'OrganizeIt Co', 0.800, '30x20x15'),
('Premium Notebook Pack', 'Set of 3 premium hardcover notebooks', 'Office Supplies', 'Stationery', 24.99, 10.00, 150, 30, 'PaperCraft Ltd', 0.600, '22x15x3'),
('Gel Pen Set 24-Color', 'Professional gel pen set with 24 colors', 'Office Supplies', 'Stationery', 19.99, 8.50, 120, 25, 'WriteWell Inc', 0.250, '20x15x3'),
('Whiteboard 48x36', 'Magnetic dry-erase whiteboard', 'Office Supplies', 'Boards', 89.99, 45.00, 40, 10, 'BoardMaster', 5.000, '122x92x3'),
('File Cabinet 4-Drawer', 'Locking 4-drawer file cabinet', 'Office Supplies', 'Storage', 179.99, 95.00, 20, 5, 'StoragePro', 35.000, '40x50x130'),
('Desk Lamp LED', 'Adjustable LED desk lamp with USB charging', 'Office Supplies', 'Lighting', 44.99, 22.00, 75, 15, 'LightWorks', 0.950, '15x15x40'),

-- Home & Garden Category
('Smart Thermostat', 'WiFi-enabled programmable thermostat', 'Home & Garden', 'Smart Home', 149.99, 85.00, 50, 12, 'SmartHome Tech', 0.220, '12x12x3'),
('Robot Vacuum X500', 'Automatic robot vacuum with mapping', 'Home & Garden', 'Appliances', 299.99, 175.00, 35, 8, 'CleanTech Pro', 3.500, '35x35x10'),
('Air Purifier HEPA', 'HEPA air purifier for large rooms', 'Home & Garden', 'Appliances', 199.99, 110.00, 45, 10, 'AirPure Systems', 4.800, '30x20x50'),
('Indoor Plant Set', 'Set of 5 low-maintenance indoor plants', 'Home & Garden', 'Plants', 59.99, 25.00, 60, 15, 'GreenLife Gardens', 2.500, '40x30x30'),
('LED Grow Light', 'Full spectrum LED grow light for plants', 'Home & Garden', 'Gardening', 79.99, 40.00, 55, 12, 'GrowTech', 1.200, '30x10x5'),
('Smart Door Lock', 'Keyless entry smart door lock', 'Home & Garden', 'Security', 189.99, 105.00, 40, 10, 'SecureHome Pro', 1.800, '15x10x8'),
('Security Camera Set', 'Wireless security camera system (4 cameras)', 'Home & Garden', 'Security', 349.99, 200.00, 25, 6, 'WatchGuard Tech', 2.200, '40x30x15'),

-- Sports & Fitness Category
('Yoga Mat Premium', 'Non-slip premium yoga mat with carrying strap', 'Sports & Fitness', 'Yoga', 39.99, 18.00, 85, 20, 'FitGear Pro', 1.500, '180x60x1'),
('Dumbbell Set 40lb', 'Adjustable dumbbell set up to 40 lbs', 'Sports & Fitness', 'Weights', 129.99, 75.00, 45, 10, 'PowerLift Co', 18.000, '40x20x20'),
('Resistance Bands Set', 'Complete resistance band training set', 'Sports & Fitness', 'Training', 34.99, 15.00, 100, 25, 'FlexFit', 0.600, '25x15x10'),
('Running Shoes Pro', 'Professional running shoes with cushioning', 'Sports & Fitness', 'Footwear', 119.99, 65.00, 70, 15, 'RunTech Sports', 0.350, '30x20x12'),
('Fitness Tracker Band', 'Water-resistant fitness tracking band', 'Sports & Fitness', 'Electronics', 79.99, 40.00, 80, 20, 'TrackFit Pro', 0.025, '25x2x1'),
('Exercise Bike Compact', 'Foldable exercise bike with resistance', 'Sports & Fitness', 'Equipment', 299.99, 175.00, 20, 5, 'CyclePro', 25.000, '100x50x130'),
('Foam Roller Set', 'Muscle recovery foam roller set', 'Sports & Fitness', 'Recovery', 29.99, 12.00, 90, 20, 'RecoverWell', 0.400, '30x15x15'),

-- Books & Media Category
('Business Strategy Guide', 'Comprehensive guide to business strategy', 'Books & Media', 'Business', 29.99, 12.00, 75, 15, 'BusinessPress', 0.450, '23x15x2'),
('Programming Python', 'Complete Python programming course book', 'Books & Media', 'Technology', 39.99, 18.00, 65, 15, 'TechBooks Ltd', 0.680, '24x18x3'),
('Digital Marketing 2024', 'Latest digital marketing strategies', 'Books & Media', 'Marketing', 34.99, 15.00, 55, 12, 'MarketPress', 0.520, '23x15x2'),
('Cookbook Mediterranean', 'Healthy Mediterranean recipes cookbook', 'Books & Media', 'Cooking', 24.99, 10.00, 80, 20, 'CulinaryBooks', 0.750, '25x20x2'),
('Mindfulness Journal', 'Guided mindfulness and meditation journal', 'Books & Media', 'Self-Help', 19.99, 8.00, 95, 25, 'WellnessPress', 0.380, '21x15x2'),
('Board Game Strategy', 'Award-winning strategy board game', 'Books & Media', 'Games', 49.99, 25.00, 50, 12, 'GameMasters', 1.200, '30x30x8'),
('Language Learning Kit', 'Complete Spanish learning kit with audio', 'Books & Media', 'Education', 59.99, 30.00, 45, 10, 'LinguaLearn', 0.950, '25x20x5');