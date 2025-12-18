# MongoDB Atlas Setup Guide

## Step 1: Create MongoDB Atlas Account
1. Go to [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
2. Click "Try Free" and create an account
3. Verify your email address

## Step 2: Create a New Cluster
1. After logging in, click "Create a New Cluster"
2. Choose the **FREE** tier (M0 Sandbox)
3. Select a cloud provider and region (choose the closest to your location)
4. Give your cluster a name (e.g., "farm-management")
5. Click "Create Cluster" (it will take 3-5 minutes to provision)

## Step 3: Create Database User
1. On the left sidebar, click "Database Access"
2. Click "Add New Database User"
3. Choose "Password" authentication
4. Create a username and strong password (save these!)
5. For database user privileges, select "Read and write to any database"
6. Click "Add User"

## Step 4: Configure Network Access
1. On the left sidebar, click "Network Access"
2. Click "Add IP Address"
3. For development, you can click "Allow Access from Anywhere" (0.0.0.0/0)
   - **Note**: For production, restrict this to specific IP addresses
4. Click "Confirm"

## Step 5: Get Connection String
1. Go back to "Clusters" (Database Deployments)
2. Click "Connect" on your cluster
3. Choose "Connect your application"
4. Copy the connection string
5. Replace `<password>` with your database user password
6. Replace `myFirstDatabase` with your preferred database name (e.g., `farm_management`)

## Step 6: Configure Your Application
1. Create a `.env` file in your project root
2. Add your connection string:
```
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/farm_management?retryWrites=true&w=majority
SECRET_KEY=your-very-secret-key-change-this-in-production
```

## Example Connection String
```
MONGODB_URI=mongodb+srv://farmuser:mypassword123@farm-management.abc123.mongodb.net/farm_management?retryWrites=true&w=majority
```

## Security Notes
- Never commit `.env` file to version control
- Use strong passwords for database users
- For production, restrict network access to specific IPs
- Consider using database-specific users with limited permissions

## Testing Connection
Once configured, your Flask application will automatically connect to MongoDB Atlas when you run it.
