#!/bin/bash

set -e  # Exit on any error

echo "🏗️  Building Poll System..."

# Step 1: Clean up existing containers
echo "🧹 Cleaning up..."
docker-compose down 2>/dev/null || true

# Step 2: Build all services
echo "🔧 Building all services..."
docker-compose build

echo "✅ All images built successfully!"
echo ""
echo "📋 Available images:"
docker images | grep -E "(poll-experiment|backend|frontend)"

echo ""
echo "🚀 To start the services:"
echo "   docker-compose up -d"