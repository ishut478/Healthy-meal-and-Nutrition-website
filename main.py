import os
import json
import requests
import random
import re
import csv
import io
import base64
from datetime import datetime, timedelta
from functools import wraps
from decimal import Decimal
from flask import Flask, request, jsonify, render_template, send_from_directory, make_response, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, jwt_required, create_access_token, get_jwt_identity, verify_jwt_in_request
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import or_, and_, func, desc, asc, case
from sqlalchemy.exc import SQLAlchemyError
import redis
import celery
from celery.schedules import crontab
import logging
from logging.handlers import RotatingFileHandler
from urllib.parse import quote
import hashlib
import uuid
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
import math

def create_notification(user_id, title, message, notification_type='info'):
    """Create a notification for a user"""
    try:
        notification = Notification(
            user_id=user_id,
            title=title,
            message=message,
            type=notification_type
        )
        db.session.add(notification)
        db.session.commit()
        return notification
    except SQLAlchemyError as e:
        app.logger.error(f"Error creating notification: {str(e)}")
        db.session.rollback()
        return None

def get_user_notifications(user_id, unread_only=False, limit=10):
    """Get notifications for a user"""
    try:
        query = Notification.query.filter_by(user_id=user_id)
        
        if unread_only:
            query = query.filter_by(is_read=False)
        
        notifications = query.order_by(desc(Notification.created_at)).limit(limit).all()
        return notifications
    except SQLAlchemyError as e:
        app.logger.error(f"Error getting notifications: {str(e)}")
        return []

def get_user_unread_count(user_id):
    """Get count of unread notifications for a user"""
    try:
        count = Notification.query.filter_by(user_id=user_id, is_read=False).count()
        return count
    except SQLAlchemyError as e:
        app.logger.error(f"Error getting unread count: {str(e)}")
        return 0

def mark_notification_read(notification_id, user_id=None):
    """Mark a notification as read"""
    try:
        query = Notification.query.filter_by(id=notification_id)
        
        if user_id:
            query = query.filter_by(user_id=user_id)
        
        notification = query.first()
        
        if notification:
            notification.is_read = True
            db.session.commit()
            return True
        return False
    except SQLAlchemyError as e:
        app.logger.error(f"Error marking notification as read: {str(e)}")
        db.session.rollback()
        return False

def create_sample_recipes():
    """Create sample recipes for the database"""
    try:
        # Check if recipes already exist
        if Recipe.query.count() > 0:
            return []
        
        sample_recipes = [
            # Breakfast Recipes
            {
                "name": "Vegetable Stir Fry",
                "description": "A healthy and colorful mix of vegetables stir-fried with minimal oil",
                "instructions": ["Heat oil in a pan", "Add vegetables and stir-fry for 5-7 minutes", "Season with spices", "Serve hot"],
                "prep_time": 10,
                "cook_time": 15,
                "servings": 2,
                "difficulty": "easy",
                "cuisine": "Asian",
                "meal_type": "dinner",
                "diet_type": "veg",
                "nutrition_info": {"calories": 180, "protein": 5, "carbs": 15, "fat": 8, "fiber": 4},
                "ingredients": [{"name": "Mixed vegetables", "quantity": 200, "unit": "g"}, {"name": "Soy sauce", "quantity": 2, "unit": "tbsp"}],
                "cost": 80,
                "health_tags": ["low_calorie", "high_fiber", "heart_friendly"],
                "image_url": "https://example.com/veg-stir-fry.jpg"
            },
            {
                "name": "Grilled Chicken Salad",
                "description": "Protein-packed salad with grilled chicken and fresh vegetables",
                "instructions": ["Season and grill chicken breast", "Chop vegetables", "Mix vegetables with grilled chicken", "Add dressing and serve"],
                "prep_time": 15,
                "cook_time": 20,
                "servings": 2,
                "difficulty": "medium",
                "cuisine": "Continental",
                "meal_type": "lunch",
                "diet_type": "non_veg",
                "nutrition_info": {"calories": 320, "protein": 35, "carbs": 12, "fat": 15, "fiber": 5},
                "ingredients": [{"name": "Chicken breast", "quantity": 200, "unit": "g"}, {"name": "Mixed greens", "quantity": 100, "unit": "g"}, {"name": "Olive oil", "quantity": 1, "unit": "tbsp"}, {"name": "Lemon juice", "quantity": 1, "unit": "tbsp"}],
                "cost": 150,
                "health_tags": ["high_protein", "low_carb", "heart_friendly"],
                "image_url": "https://example.com/chicken-salad.jpg"
            },
            {
                "name": "Quinoa Buddha Bowl",
                "description": "Nutritious bowl with quinoa, roasted vegetables, and tahini dressing",
                "instructions": ["Cook quinoa", "Roast vegetables", "Assemble bowl with quinoa and vegetables", "Drizzle with tahini dressing"],
                "prep_time": 15,
                "cook_time": 25,
                "servings": 2,
                "difficulty": "medium",
                "cuisine": "Fusion",
                "meal_type": "lunch",
                "diet_type": "veg",
                "nutrition_info": {"calories": 380, "protein": 12, "carbs": 45, "fat": 18, "fiber": 8},
                "ingredients": [{"name": "Quinoa", "quantity": 100, "unit": "g"}, {"name": "Mixed vegetables", "quantity": 200, "unit": "g"}, {"name": "Tahini", "quantity": 2, "unit": "tbsp"}],
                "cost": 120,
                "health_tags": ["high_protein", "high_fiber", "gluten_free"],
                "image_url": "https://example.com/quinoa-bowl.jpg"
            },
            {
                "name": "Egg Masala",
                "description": "Spicy and flavorful Indian egg curry",
                "instructions": ["Hard boil eggs", "Prepare onion-tomato base", "Add spices and cook", "Add eggs and simmer"],
                "prep_time": 10,
                "cook_time": 20,
                "servings": 2,
                "difficulty": "medium",
                "cuisine": "Indian",
                "meal_type": "dinner",
                "diet_type": "eggetarian",
                "nutrition_info": {"calories": 240, "protein": 18, "carbs": 10, "fat": 15, "fiber": 3},
                "ingredients": [{"name": "Eggs", "quantity": 4, "unit": "pieces"}, {"name": "Onion", "quantity": 2, "unit": "pieces"}, {"name": "Tomato", "quantity": 2, "unit": "pieces"}, {"name": "Ginger garlic paste", "quantity": 1, "unit": "tbsp"}],
                "cost": 60,
                "health_tags": ["high_protein"],
                "image_url": "https://example.com/egg-masala.jpg"
            },
            {
                "name": "Oatmeal with Fruits",
                "description": "Healthy breakfast with oats and fresh fruits",
                "instructions": ["Cook oats with milk or water", "Top with sliced fruits", "Add nuts and seeds", "Drizzle with honey"],
                "prep_time": 5,
                "cook_time": 10,
                "servings": 1,
                "difficulty": "easy",
                "cuisine": "Continental",
                "meal_type": "breakfast",
                "diet_type": "veg",
                "nutrition_info": {"calories": 280, "protein": 8, "carbs": 45, "fat": 8, "fiber": 6},
                "ingredients": [{"name": "Oats", "quantity": 40, "unit": "g"}, {"name": "Mixed fruits", "quantity": 100, "unit": "g"}, {"name": "Honey", "quantity": 1, "unit": "tbsp"}, {"name": "Almonds", "quantity": 10, "unit": "g"}],
                "cost": 50,
                "health_tags": ["high_fiber", "heart_friendly"],
                "image_url": "https://example.com/oatmeal-fruits.jpg"
            },
            # Additional Breakfast Recipes
            {
                "name": "Poha (Flattened Rice)",
                "description": "Light and healthy Indian breakfast made with flattened rice, peanuts, and spices",
                "instructions": ["Rinse and drain poha", "Temper mustard seeds, curry leaves, and peanuts", "Add turmeric and poha", "Garnish with coriander and lemon"],
                "prep_time": 10,
                "cook_time": 10,
                "servings": 2,
                "difficulty": "easy",
                "cuisine": "Indian",
                "meal_type": "breakfast",
                "diet_type": "veg",
                "nutrition_info": {"calories": 250, "protein": 6, "carbs": 42, "fat": 7, "fiber": 3},
                "ingredients": [{"name": "Poha", "quantity": 100, "unit": "g"}, {"name": "Peanuts", "quantity": 20, "unit": "g"}, {"name": "Mustard seeds", "quantity": 0.5, "unit": "tsp"}, {"name": "Curry leaves", "quantity": 10, "unit": "pieces"}, {"name": "Turmeric", "quantity": 0.25, "unit": "tsp"}, {"name": "Lemon", "quantity": 1, "unit": "piece"}],
                "cost": 30,
                "health_tags": ["low_calorie", "quick", "budget_friendly"],
                "image_url": "https://example.com/poha.jpg"
            },
            {
                "name": "Masala Dosa",
                "description": "Crispy South Indian crepe filled with spiced potato filling",
                "instructions": ["Prepare dosa batter", "Cook potatoes with mustard seeds and turmeric", "Spread batter on hot tawa", "Add potato filling and fold"],
                "prep_time": 20,
                "cook_time": 25,
                "servings": 3,
                "difficulty": "medium",
                "cuisine": "South Indian",
                "meal_type": "breakfast",
                "diet_type": "veg",
                "nutrition_info": {"calories": 320, "protein": 8, "carbs": 55, "fat": 8, "fiber": 4},
                "ingredients": [{"name": "Rice", "quantity": 100, "unit": "g"}, {"name": "Urad dal", "quantity": 30, "unit": "g"}, {"name": "Potato", "quantity": 200, "unit": "g"}, {"name": "Mustard seeds", "quantity": 0.5, "unit": "tsp"}, {"name": "Green chili", "quantity": 2, "unit": "pieces"}],
                "cost": 45,
                "health_tags": ["fermented", "probiotic"],
                "image_url": "https://example.com/masala-dosa.jpg"
            },
            {
                "name": "Paneer Paratha",
                "description": "Whole wheat flatbread stuffed with spiced cottage cheese",
                "instructions": ["Prepare wheat dough", "Mix grated paneer with spices", "Stuff dough with paneer mixture", "Roll and cook on tawa with ghee"],
                "prep_time": 20,
                "cook_time": 20,
                "servings": 2,
                "difficulty": "medium",
                "cuisine": "Indian",
                "meal_type": "breakfast",
                "diet_type": "veg",
                "nutrition_info": {"calories": 380, "protein": 14, "carbs": 35, "fat": 20, "fiber": 5},
                "ingredients": [{"name": "Whole wheat flour", "quantity": 150, "unit": "g"}, {"name": "Paneer", "quantity": 100, "unit": "g"}, {"name": "Ghee", "quantity": 2, "unit": "tbsp"}, {"name": "Green chili", "quantity": 2, "unit": "pieces"}, {"name": "Coriander leaves", "quantity": 10, "unit": "g"}],
                "cost": 70,
                "health_tags": ["high_protein", "filling"],
                "image_url": "https://example.com/paneer-paratha.jpg"
            },
            {
                "name": "Fruit Smoothie Bowl",
                "description": "Nutritious bowl with blended fruits topped with granola and seeds",
                "instructions": ["Blend frozen fruits with yogurt", "Pour into bowl", "Top with granola, chia seeds, and fresh fruits", "Serve immediately"],
                "prep_time": 10,
                "cook_time": 0,
                "servings": 1,
                "difficulty": "easy",
                "cuisine": "Continental",
                "meal_type": "breakfast",
                "diet_type": "veg",
                "nutrition_info": {"calories": 350, "protein": 10, "carbs": 60, "fat": 8, "fiber": 8},
                "ingredients": [{"name": "Mixed berries", "quantity": 100, "unit": "g"}, {"name": "Banana", "quantity": 1, "unit": "piece"}, {"name": "Yogurt", "quantity": 100, "unit": "g"}, {"name": "Granola", "quantity": 30, "unit": "g"}, {"name": "Chia seeds", "quantity": 1, "unit": "tbsp"}],
                "cost": 80,
                "health_tags": ["high_fiber", "antioxidant", "probiotic"],
                "image_url": "https://example.com/smoothie-bowl.jpg"
            },
            {
                "name": "Upma",
                "description": "Savory semolina porridge with vegetables and tempered spices",
                "instructions": ["Roast semolina until golden", "Temper mustard seeds and vegetables", "Add water and semolina", "Cook until fluffy"],
                "prep_time": 10,
                "cook_time": 15,
                "servings": 2,
                "difficulty": "easy",
                "cuisine": "South Indian",
                "meal_type": "breakfast",
                "diet_type": "veg",
                "nutrition_info": {"calories": 220, "protein": 5, "carbs": 38, "fat": 6, "fiber": 3},
                "ingredients": [{"name": "Semolina", "quantity": 80, "unit": "g"}, {"name": "Mixed vegetables", "quantity": 50, "unit": "g"}, {"name": "Mustard seeds", "quantity": 0.5, "unit": "tsp"}, {"name": "Curry leaves", "quantity": 8, "unit": "pieces"}, {"name": "Green chili", "quantity": 1, "unit": "piece"}],
                "cost": 25,
                "health_tags": ["low_calorie", "budget_friendly", "quick"],
                "image_url": "https://example.com/upma.jpg"
            },
            # Lunch Recipes
            {
                "name": "Dal Tadka with Rice",
                "description": "Classic Indian lentil curry tempered with spices, served with steamed rice",
                "instructions": ["Pressure cook dal with turmeric", "Prepare tadka with ghee, cumin, and garlic", "Add tadka to cooked dal", "Serve with steamed rice"],
                "prep_time": 10,
                "cook_time": 25,
                "servings": 2,
                "difficulty": "easy",
                "cuisine": "Indian",
                "meal_type": "lunch",
                "diet_type": "veg",
                "nutrition_info": {"calories": 420, "protein": 15, "carbs": 65, "fat": 10, "fiber": 8},
                "ingredients": [{"name": "Toor dal", "quantity": 80, "unit": "g"}, {"name": "Rice", "quantity": 100, "unit": "g"}, {"name": "Ghee", "quantity": 1, "unit": "tbsp"}, {"name": "Cumin seeds", "quantity": 0.5, "unit": "tsp"}, {"name": "Garlic", "quantity": 3, "unit": "cloves"}, {"name": "Tomato", "quantity": 1, "unit": "piece"}],
                "cost": 55,
                "health_tags": ["high_protein", "high_fiber", "budget_friendly"],
                "image_url": "https://example.com/dal-tadka.jpg"
            },
            {
                "name": "Chicken Biryani",
                "description": "Aromatic basmati rice cooked with marinated chicken and fragrant spices",
                "instructions": ["Marinate chicken with yogurt and spices", "Parboil rice with whole spices", "Layer chicken and rice", "Dum cook on low heat"],
                "prep_time": 30,
                "cook_time": 45,
                "servings": 3,
                "difficulty": "hard",
                "cuisine": "Indian",
                "meal_type": "lunch",
                "diet_type": "non_veg",
                "nutrition_info": {"calories": 520, "protein": 28, "carbs": 55, "fat": 20, "fiber": 3},
                "ingredients": [{"name": "Basmati rice", "quantity": 200, "unit": "g"}, {"name": "Chicken", "quantity": 300, "unit": "g"}, {"name": "Yogurt", "quantity": 100, "unit": "g"}, {"name": "Biryani masala", "quantity": 2, "unit": "tbsp"}, {"name": "Saffron", "quantity": 0.1, "unit": "g"}, {"name": "Fried onions", "quantity": 30, "unit": "g"}],
                "cost": 180,
                "health_tags": ["high_protein", "filling"],
                "image_url": "https://example.com/chicken-biryani.jpg"
            },
            {
                "name": "Palak Paneer",
                "description": "Cottage cheese cubes in creamy spinach gravy",
                "instructions": ["Blanch and puree spinach", "Sauté paneer cubes lightly", "Cook spinach puree with spices", "Add paneer and simmer"],
                "prep_time": 15,
                "cook_time": 20,
                "servings": 2,
                "difficulty": "medium",
                "cuisine": "Indian",
                "meal_type": "lunch",
                "diet_type": "veg",
                "nutrition_info": {"calories": 340, "protein": 16, "carbs": 12, "fat": 24, "fiber": 5},
                "ingredients": [{"name": "Paneer", "quantity": 150, "unit": "g"}, {"name": "Spinach", "quantity": 200, "unit": "g"}, {"name": "Cream", "quantity": 2, "unit": "tbsp"}, {"name": "Ginger garlic paste", "quantity": 1, "unit": "tbsp"}, {"name": "Cumin seeds", "quantity": 0.5, "unit": "tsp"}],
                "cost": 90,
                "health_tags": ["high_protein", "iron_rich", "calcium_rich"],
                "image_url": "https://example.com/palak-paneer.jpg"
            },
            {
                "name": "Greek Salad with Grilled Fish",
                "description": "Fresh Mediterranean salad with grilled fish fillet",
                "instructions": ["Season and grill fish fillet", "Chop vegetables into chunks", "Mix vegetables with feta and olives", "Drizzle with olive oil and lemon"],
                "prep_time": 15,
                "cook_time": 15,
                "servings": 2,
                "difficulty": "easy",
                "cuisine": "Mediterranean",
                "meal_type": "lunch",
                "diet_type": "non_veg",
                "nutrition_info": {"calories": 380, "protein": 32, "carbs": 10, "fat": 22, "fiber": 4},
                "ingredients": [{"name": "Fish fillet", "quantity": 200, "unit": "g"}, {"name": "Cucumber", "quantity": 1, "unit": "piece"}, {"name": "Tomato", "quantity": 2, "unit": "pieces"}, {"name": "Feta cheese", "quantity": 50, "unit": "g"}, {"name": "Olives", "quantity": 20, "unit": "g"}, {"name": "Olive oil", "quantity": 2, "unit": "tbsp"}],
                "cost": 200,
                "health_tags": ["high_protein", "omega_3", "heart_friendly", "low_carb"],
                "image_url": "https://example.com/greek-salad-fish.jpg"
            },
            # Dinner Recipes
            {
                "name": "Vegetable Khichdi",
                "description": "Comforting one-pot meal with rice, lentils, and vegetables",
                "instructions": ["Wash and soak rice and dal", "Sauté vegetables with spices", "Add rice, dal, and water", "Pressure cook until soft"],
                "prep_time": 10,
                "cook_time": 20,
                "servings": 2,
                "difficulty": "easy",
                "cuisine": "Indian",
                "meal_type": "dinner",
                "diet_type": "veg",
                "nutrition_info": {"calories": 280, "protein": 10, "carbs": 48, "fat": 6, "fiber": 5},
                "ingredients": [{"name": "Rice", "quantity": 60, "unit": "g"}, {"name": "Moong dal", "quantity": 40, "unit": "g"}, {"name": "Mixed vegetables", "quantity": 100, "unit": "g"}, {"name": "Ghee", "quantity": 1, "unit": "tbsp"}, {"name": "Cumin seeds", "quantity": 0.5, "unit": "tsp"}],
                "cost": 40,
                "health_tags": ["easy_digest", "comfort_food", "budget_friendly"],
                "image_url": "https://example.com/khichdi.jpg"
            },
            {
                "name": "Grilled Chicken with Roasted Vegetables",
                "description": "Lean protein with colorful roasted seasonal vegetables",
                "instructions": ["Marinate chicken with herbs", "Cut vegetables into chunks", "Grill chicken and roast vegetables", "Serve together"],
                "prep_time": 15,
                "cook_time": 30,
                "servings": 2,
                "difficulty": "medium",
                "cuisine": "Continental",
                "meal_type": "dinner",
                "diet_type": "non_veg",
                "nutrition_info": {"calories": 380, "protein": 38, "carbs": 18, "fat": 16, "fiber": 6},
                "ingredients": [{"name": "Chicken breast", "quantity": 200, "unit": "g"}, {"name": "Broccoli", "quantity": 100, "unit": "g"}, {"name": "Bell pepper", "quantity": 1, "unit": "piece"}, {"name": "Zucchini", "quantity": 1, "unit": "piece"}, {"name": "Olive oil", "quantity": 2, "unit": "tbsp"}, {"name": "Rosemary", "quantity": 1, "unit": "tsp"}],
                "cost": 180,
                "health_tags": ["high_protein", "low_carb", "heart_friendly"],
                "image_url": "https://example.com/grilled-chicken-veggies.jpg"
            },
            {
                "name": "Mushroom Soup",
                "description": "Creamy and comforting mushroom soup perfect for light dinners",
                "instructions": ["Sauté mushrooms with onions", "Add vegetable stock and simmer", "Blend until smooth", "Add cream and seasonings"],
                "prep_time": 10,
                "cook_time": 20,
                "servings": 2,
                "difficulty": "easy",
                "cuisine": "Continental",
                "meal_type": "dinner",
                "diet_type": "veg",
                "nutrition_info": {"calories": 180, "protein": 6, "carbs": 12, "fat": 12, "fiber": 3},
                "ingredients": [{"name": "Mushrooms", "quantity": 200, "unit": "g"}, {"name": "Onion", "quantity": 1, "unit": "piece"}, {"name": "Cream", "quantity": 3, "unit": "tbsp"}, {"name": "Vegetable stock", "quantity": 300, "unit": "ml"}, {"name": "Thyme", "quantity": 0.5, "unit": "tsp"}],
                "cost": 80,
                "health_tags": ["low_calorie", "comfort_food"],
                "image_url": "https://example.com/mushroom-soup.jpg"
            },
            # Snack Recipes
            {
                "name": "Hummus with Veggie Sticks",
                "description": "Creamy chickpea dip served with fresh vegetable sticks",
                "instructions": ["Blend chickpeas with tahini and lemon", "Season with garlic and salt", "Cut vegetables into sticks", "Serve hummus with veggie sticks"],
                "prep_time": 15,
                "cook_time": 0,
                "servings": 2,
                "difficulty": "easy",
                "cuisine": "Mediterranean",
                "meal_type": "snack",
                "diet_type": "veg",
                "nutrition_info": {"calories": 200, "protein": 8, "carbs": 22, "fat": 10, "fiber": 6},
                "ingredients": [{"name": "Chickpeas", "quantity": 100, "unit": "g"}, {"name": "Tahini", "quantity": 2, "unit": "tbsp"}, {"name": "Lemon juice", "quantity": 2, "unit": "tbsp"}, {"name": "Carrot", "quantity": 1, "unit": "piece"}, {"name": "Cucumber", "quantity": 1, "unit": "piece"}, {"name": "Celery", "quantity": 2, "unit": "stalks"}],
                "cost": 50,
                "health_tags": ["high_fiber", "high_protein", "vegan"],
                "image_url": "https://example.com/hummus-veggies.jpg"
            },
            {
                "name": "Fruit Chaat",
                "description": "Spicy and tangy Indian fruit salad with chaat masala",
                "instructions": ["Cut mixed fruits into pieces", "Mix with lemon juice and chaat masala", "Add roasted cumin powder", "Garnish with coriander"],
                "prep_time": 10,
                "cook_time": 0,
                "servings": 2,
                "difficulty": "easy",
                "cuisine": "Indian",
                "meal_type": "snack",
                "diet_type": "veg",
                "nutrition_info": {"calories": 150, "protein": 2, "carbs": 35, "fat": 1, "fiber": 5},
                "ingredients": [{"name": "Mixed fruits", "quantity": 200, "unit": "g"}, {"name": "Lemon juice", "quantity": 1, "unit": "tbsp"}, {"name": "Chaat masala", "quantity": 0.5, "unit": "tsp"}, {"name": "Roasted cumin powder", "quantity": 0.25, "unit": "tsp"}, {"name": "Coriander leaves", "quantity": 5, "unit": "g"}],
                "cost": 40,
                "health_tags": ["low_calorie", "vitamin_c", "antioxidant"],
                "image_url": "https://example.com/fruit-chaat.jpg"
            },
            {
                "name": "Roasted Makhana",
                "description": "Crunchy roasted fox nuts seasoned with spices",
                "instructions": ["Dry roast makhana until crispy", "Add ghee and spices", "Toss well and roast for 2 more minutes", "Let cool and serve"],
                "prep_time": 5,
                "cook_time": 10,
                "servings": 2,
                "difficulty": "easy",
                "cuisine": "Indian",
                "meal_type": "snack",
                "diet_type": "veg",
                "nutrition_info": {"calories": 120, "protein": 4, "carbs": 18, "fat": 4, "fiber": 2},
                "ingredients": [{"name": "Makhana", "quantity": 50, "unit": "g"}, {"name": "Ghee", "quantity": 1, "unit": "tsp"}, {"name": "Salt", "quantity": 0.25, "unit": "tsp"}, {"name": "Black pepper", "quantity": 0.25, "unit": "tsp"}, {"name": "Chat masala", "quantity": 0.25, "unit": "tsp"}],
                "cost": 35,
                "health_tags": ["low_calorie", "gluten_free", "light"],
                "image_url": "https://example.com/roasted-makhana.jpg"
            },
            # Fruit Salad Recipes
            {
                "name": "Tropical Fruit Salad",
                "description": "Refreshing mix of tropical fruits with honey lime dressing",
                "instructions": ["Cut all fruits into bite-sized pieces", "Mix honey with lime juice", "Toss fruits with dressing", "Chill before serving"],
                "prep_time": 15,
                "cook_time": 0,
                "servings": 3,
                "difficulty": "easy",
                "cuisine": "Continental",
                "meal_type": "snack",
                "diet_type": "veg",
                "nutrition_info": {"calories": 180, "protein": 2, "carbs": 42, "fat": 1, "fiber": 6},
                "ingredients": [{"name": "Mango", "quantity": 1, "unit": "piece"}, {"name": "Pineapple", "quantity": 100, "unit": "g"}, {"name": "Papaya", "quantity": 100, "unit": "g"}, {"name": "Honey", "quantity": 2, "unit": "tbsp"}, {"name": "Lime juice", "quantity": 1, "unit": "tbsp"}, {"name": "Mint leaves", "quantity": 5, "unit": "g"}],
                "cost": 70,
                "health_tags": ["vitamin_c", "antioxidant", "low_fat"],
                "image_url": "https://example.com/tropical-fruit-salad.jpg"
            },
            {
                "name": "Berry Yogurt Parfait",
                "description": "Layered dessert with berries, yogurt, and granola",
                "instructions": ["Layer yogurt in a glass", "Add mixed berries", "Sprinkle granola", "Repeat layers and serve"],
                "prep_time": 10,
                "cook_time": 0,
                "servings": 1,
                "difficulty": "easy",
                "cuisine": "Continental",
                "meal_type": "snack",
                "diet_type": "veg",
                "nutrition_info": {"calories": 280, "protein": 12, "carbs": 38, "fat": 8, "fiber": 5},
                "ingredients": [{"name": "Greek yogurt", "quantity": 150, "unit": "g"}, {"name": "Mixed berries", "quantity": 80, "unit": "g"}, {"name": "Granola", "quantity": 30, "unit": "g"}, {"name": "Honey", "quantity": 1, "unit": "tbsp"}],
                "cost": 65,
                "health_tags": ["probiotic", "high_protein", "antioxidant"],
                "image_url": "https://example.com/berry-parfait.jpg"
            },
            # Budget-Friendly Recipes
            {
                "name": "Aloo Gobi",
                "description": "Classic Indian dry curry with potatoes and cauliflower",
                "instructions": ["Cut potatoes and cauliflower", "Temper cumin and turmeric", "Add vegetables and cook covered", "Garnish with coriander"],
                "prep_time": 15,
                "cook_time": 25,
                "servings": 3,
                "difficulty": "easy",
                "cuisine": "Indian",
                "meal_type": "dinner",
                "diet_type": "veg",
                "nutrition_info": {"calories": 180, "protein": 4, "carbs": 30, "fat": 6, "fiber": 5},
                "ingredients": [{"name": "Potato", "quantity": 300, "unit": "g"}, {"name": "Cauliflower", "quantity": 200, "unit": "g"}, {"name": "Cumin seeds", "quantity": 0.5, "unit": "tsp"}, {"name": "Turmeric", "quantity": 0.25, "unit": "tsp"}, {"name": "Coriander leaves", "quantity": 10, "unit": "g"}],
                "cost": 35,
                "health_tags": ["budget_friendly", "high_fiber", "low_calorie"],
                "image_url": "https://example.com/aloo-gobi.jpg"
            },
            {
                "name": "Rajma Masala",
                "description": "Kidney beans curry in spiced tomato gravy",
                "instructions": ["Soak and pressure cook rajma", "Prepare onion-tomato masala", "Add cooked rajma and simmer", "Garnish with cream and coriander"],
                "prep_time": 15,
                "cook_time": 30,
                "servings": 3,
                "difficulty": "medium",
                "cuisine": "Indian",
                "meal_type": "lunch",
                "diet_type": "veg",
                "nutrition_info": {"calories": 320, "protein": 14, "carbs": 42, "fat": 10, "fiber": 12},
                "ingredients": [{"name": "Rajma", "quantity": 100, "unit": "g"}, {"name": "Onion", "quantity": 2, "unit": "pieces"}, {"name": "Tomato", "quantity": 3, "unit": "pieces"}, {"name": "Ginger garlic paste", "quantity": 1, "unit": "tbsp"}, {"name": "Garam masala", "quantity": 1, "unit": "tsp"}],
                "cost": 50,
                "health_tags": ["high_protein", "high_fiber", "budget_friendly"],
                "image_url": "https://example.com/rajma.jpg"
            }
        ]
        
        created_recipes = []
        for recipe_data in sample_recipes:
            recipe = Recipe(
                name=recipe_data["name"],
                description=recipe_data["description"],
                instructions=json.dumps(recipe_data["instructions"]),
                prep_time=recipe_data["prep_time"],
                cook_time=recipe_data["cook_time"],
                servings=recipe_data["servings"],
                difficulty=recipe_data["difficulty"],
                cuisine=recipe_data["cuisine"],
                meal_type=recipe_data["meal_type"],
                diet_type=recipe_data["diet_type"],
                nutrition_info=json.dumps(recipe_data["nutrition_info"]),
                ingredients=json.dumps(recipe_data["ingredients"]),
                cost=recipe_data["cost"],
                health_tags=json.dumps(recipe_data["health_tags"]),
                image_url=recipe_data["image_url"],
                is_approved=True
            )
            db.session.add(recipe)
            created_recipes.append(recipe)
        
        db.session.commit()
        return created_recipes
    except SQLAlchemyError as e:
        app.logger.error(f"Error creating sample recipes: {str(e)}")
        db.session.rollback()
        return []

def create_sample_products():
    """Create sample products for the database"""
    try:
        # Check if products already exist
        if FoodProduct.query.count() > 0:
            return []
        
        sample_products = [
            {
                "barcode": "8901088105083",
                "name": "Amul Pure Ghee",
                "brand": "Amul",
                "category": "Dairy",
                "ingredients": "Milk Fat",
                "nutrition_info": {"calories": 897, "protein": 0, "carbs": 0, "fat": 99.8, "sodium": 0},
                "health_score": 40,
                "processed_level": 2,
                "price": 120,  # Reduced from 450 to 120
                "image_url": "https://example.com/amul-ghee.jpg",
                "serving_size": "100",
                "serving_size_unit": "g"
            },
            {
                "barcode": "8901730124288",
                "name": "Fortune Sunflower Oil",
                "brand": "Fortune",
                "category": "Cooking Oil",
                "ingredients": "Refined Sunflower Oil",
                "nutrition_info": {"calories": 884, "protein": 0, "carbs": 0, "fat": 100, "sodium": 0},
                "health_score": 45,
                "processed_level": 3,
                "price": 110,  # Reduced from 150 to 110
                "image_url": "https://example.com/fortune-oil.jpg",
                "serving_size": "100",
                "serving_size_unit": "ml"
            },
            {
                "barcode": "8901058348187",
                "name": "Tata Salt",
                "brand": "Tata",
                "category": "Spices",
                "ingredients": "Salt, Iodine",
                "nutrition_info": {"calories": 0, "protein": 0, "carbs": 0, "fat": 0, "sodium": 38758},
                "health_score": 30,
                "processed_level": 2,
                "price": 20,
                "image_url": "https://example.com/tata-salt.jpg",
                "serving_size": "1",
                "serving_size_unit": "g"
            },
            {
                "barcode": "8901030010451",
                "name": "Aashirvaad Atta",
                "brand": "Aashirvaad",
                "category": "Flour",
                "ingredients": "Whole Wheat Flour",
                "nutrition_info": {"calories": 340, "protein": 12, "carbs": 70, "fat": 2, "fiber": 10},
                "health_score": 75,
                "processed_level": 2,
                "price": 80,  # Reduced from 200 to 80
                "image_url": "https://example.com/aashirvaad-atta.jpg",
                "serving_size": "100",
                "serving_size_unit": "g"
            },
            {
                "barcode": "8904004200186",
                "name": "Maggi Noodles",
                "brand": "Maggi",
                "category": "Instant Food",
                "ingredients": "Wheat Flour, Edible Vegetable Oil, Salt, Minerals, etc.",
                "nutrition_info": {"calories": 445, "protein": 8, "carbs": 62, "fat": 18, "fiber": 3},
                "health_score": 25,
                "processed_level": 4,
                "price": 15,  # Reduced from 25 to 15
                "image_url": "https://example.com/maggi-noodles.jpg",
                "serving_size": "70",
                "serving_size_unit": "g"
            }
        ]
        
        created_products = []
        for product_data in sample_products:
            product = FoodProduct(
                barcode=product_data["barcode"],
                name=product_data["name"],
                brand=product_data["brand"],
                category=product_data["category"],
                ingredients=product_data["ingredients"],
                nutrition_info=json.dumps(product_data["nutrition_info"]),
                health_score=product_data["health_score"],
                processed_level=product_data["processed_level"],
                price=product_data["price"],
                image_url=product_data["image_url"],
                serving_size=product_data["serving_size"],
                serving_size_unit=product_data["serving_size_unit"],
                data_source="sample"
            )
            db.session.add(product)
            created_products.append(product)
        
        db.session.commit()
        return created_products
    except SQLAlchemyError as e:
        app.logger.error(f"Error creating sample products: {str(e)}")
        db.session.rollback()
        return []

def ensure_catalog_products():
    """Ensure common vegetables/fruits/nuts exist so admin can manage prices."""
    catalog = [
        ("CAT-VEG-ONION", "Onion", "Fresh Farm", "Vegetables", 40),
        ("CAT-VEG-TOMATO", "Tomato", "Fresh Farm", "Vegetables", 35),
        ("CAT-VEG-POTATO", "Potato", "Fresh Farm", "Vegetables", 30),
        ("CAT-VEG-CARROT", "Carrot", "Fresh Farm", "Vegetables", 50),
        ("CAT-VEG-SPINACH", "Spinach", "Fresh Farm", "Vegetables", 50),
        ("CAT-FRU-APPLE", "Apple", "Fresh Farm", "Fruits", 140),
        ("CAT-FRU-BANANA", "Banana", "Fresh Farm", "Fruits", 45),
        ("CAT-FRU-ORANGE", "Orange", "Fresh Farm", "Fruits", 90),
        ("CAT-FRU-GRAPES", "Grapes", "Fresh Farm", "Fruits", 110),
        ("CAT-NUT-ALMOND", "Almonds", "Nutri Choice", "Nuts", 800),
        ("CAT-NUT-WALNUT", "Walnuts", "Nutri Choice", "Nuts", 900),
        ("CAT-NUT-CASHEW", "Cashews", "Nutri Choice", "Nuts", 850)
    ]
    created = 0
    try:
        for barcode, name, brand, category, price in catalog:
            existing = FoodProduct.query.filter(
                func.lower(FoodProduct.name) == name.lower(),
                func.lower(FoodProduct.brand) == brand.lower()
            ).first()
            if existing:
                continue
            p = FoodProduct(
                barcode=barcode,
                name=name,
                brand=brand,
                category=category,
                ingredients=json.dumps([{"name": name, "safety_level": "safe"}]),
                nutrition_info=json.dumps({}),
                health_score=75,
                processed_level=1,
                price=float(price),
                quantity='1kg',
                serving_size='100',
                serving_size_unit='g',
                data_source='catalog_seed'
            )
            db.session.add(p)
            created += 1
        if created:
            db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()

def set_system_setting(key, value):
    """Set a system setting in the database"""
    try:
        setting = SystemSettings.query.filter_by(key=key).first()
        
        if setting:
            setting.value = str(value)
            setting.updated_at = datetime.utcnow()
        else:
            setting = SystemSettings(
                key=key,
                value=str(value),
                description=f"System setting for {key}"
            )
            db.session.add(setting)
        
        db.session.commit()
        return setting
    except SQLAlchemyError as e:
        app.logger.error(f"Error setting system setting: {str(e)}")
        db.session.rollback()
        return None

# Create necessary directories
os.makedirs('logs', exist_ok=True)
os.makedirs('uploads', exist_ok=True)
os.makedirs('static', exist_ok=True)
os.makedirs('templates', exist_ok=True)
os.makedirs('exports', exist_ok=True)

# Configuration
class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here-change-in-production'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///healthymeal.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-string-change-in-production'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    REDIS_URL = os.environ.get('REDIS_URL') or 'redis://localhost:6379/0'
    CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL') or 'redis://localhost:6379/0'
    CELERY_RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND') or 'redis://localhost:6379/0'
    USDA_API_KEY = os.environ.get('USDA_API_KEY') or 'DEMO_KEY'
    UPLOAD_FOLDER = 'uploads'
    EXPORT_FOLDER = 'exports'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    ITEMS_PER_PAGE = 20
    MAX_LOGIN_ATTEMPTS = 5
    LOCKOUT_DURATION = 15
    MEAL_PLAN_VARIETY_DAYS = 3
    ENABLE_MANUAL_ENTRY = True
    
    # Email configuration
    MAIL_SERVER = os.environ.get('MAIL_SERVER')
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() in ['true', 'on', '1']
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')

# Initialize Flask App
app = Flask(__name__)
app.config.from_object(Config)

# Setup logging - safe for Windows with Flask debug reloader
try:
    if not os.path.exists('logs'):
        os.mkdir('logs')
    log_file = os.path.join('logs', 'healthymeal.log')
    # Check if file is accessible before setting up handler
    try:
        file_handler = RotatingFileHandler(log_file, maxBytes=10240, backupCount=10)
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
    except (PermissionError, OSError) as log_err:
        # On Windows, the file may be locked by the reloader process
        print(f'Warning: Could not set up file logging: {log_err}')
except Exception as dir_err:
    print(f'Warning: Could not create logs directory: {dir_err}')
app.logger.setLevel(logging.INFO)
app.logger.info('HealthyMeal startup')

# Initialize Extensions
db = SQLAlchemy(app)
jwt = JWTManager(app)

# Redis connection with fallback
redis_client = None
try:
    redis_client = redis.from_url(app.config['REDIS_URL'])
    redis_client.ping()
    app.logger.info('Redis connection established')
except Exception as e:
    print(f'Warning: Redis connection failed: {str(e)}')
    redis_client = None

# Initialize Celery
celery_app = None
try:
    if redis_client:  # Only initialize Celery if Redis is available
        celery_app = celery.Celery(app.name, broker=app.config['CELERY_BROKER_URL'])
        celery_app.conf.update(app.config)
        app.logger.info('Celery connection established')
except Exception as e:
    app.logger.warning(f'Celery initialization failed: {str(e)}')
    celery_app = None

# Helper dataclasses
@dataclass
class NutrientInfo:
    name: str
    value: float
    unit: str

@dataclass
class ProductAlternative:
    id: int
    name: str
    brand: str
    price: float
    health_score: int
    image_url: str

# Database Models
class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_verified = db.Column(db.Boolean, default=False)
    verification_token = db.Column(db.String(255), nullable=True)
    reset_token = db.Column(db.String(255), nullable=True)
    reset_token_expires = db.Column(db.DateTime, nullable=True)
    login_attempts = db.Column(db.Integer, default=0)
    locked_until = db.Column(db.DateTime, nullable=True)
    last_login = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    profile = db.relationship('UserProfile', backref='user', uselist=False, lazy='joined', cascade='all, delete-orphan')
    meal_plans = db.relationship('MealPlan', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    nutrition_logs = db.relationship('NutritionLog', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    shopping_lists = db.relationship('ShoppingList', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    user_products = db.relationship('UserProduct', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    inventory_items = db.relationship('InventoryItem', lazy='dynamic', cascade='all, delete-orphan', overlaps="inventory_items")
    inventory_alerts = db.relationship('InventoryAlert', lazy='dynamic', cascade='all, delete-orphan', overlaps="inventory_alerts")
    barcode_scans = db.relationship('BarcodeScan', lazy='dynamic', cascade='all, delete-orphan', overlaps="barcode_scans")
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_locked(self):
        return self.locked_until and self.locked_until > datetime.utcnow()
    
    def to_dict(self, include_sensitive=False):
        result = {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'is_admin': self.is_admin,
            'is_verified': self.is_verified,
            'created_at': self.created_at.isoformat(),
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
        
        if include_sensitive:
            result['profile'] = self.profile.to_dict() if self.profile else None
            
        return result

class UserProfile(db.Model):
    __tablename__ = 'user_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    height = db.Column(db.Float)
    weight = db.Column(db.Float)
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    activity_level = db.Column(db.String(20))
    health_conditions = db.Column(db.Text)
    diet_preferences = db.Column(db.String(20))
    allergies = db.Column(db.Text)
    state = db.Column(db.String(50))
    city = db.Column(db.String(50))
    budget = db.Column(db.Float)
    health_goal = db.Column(db.String(30))
    preferred_cuisines = db.Column(db.Text)
    disliked_ingredients = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'height': self.height,
            'weight': self.weight,
            'age': self.age,
            'gender': self.gender,
            'activity_level': self.activity_level,
            'health_conditions': json.loads(self.health_conditions) if self.health_conditions else [],
            'diet_preferences': self.diet_preferences,
            'allergies': json.loads(self.allergies) if self.allergies else [],
            'state': self.state,
            'city': self.city,
            'budget': self.budget,
            'health_goal': self.health_goal,
            'preferred_cuisines': json.loads(self.preferred_cuisines) if self.preferred_cuisines else [],
            'disliked_ingredients': json.loads(self.disliked_ingredients) if self.disliked_ingredients else []
        }

class FoodProduct(db.Model):
    __tablename__ = 'food_products'
    
    id = db.Column(db.Integer, primary_key=True)
    barcode = db.Column(db.String(50), unique=True, nullable=True)
    fdc_id = db.Column(db.Integer, nullable=True)
    name = db.Column(db.String(200), nullable=False)
    brand = db.Column(db.String(100))
    description = db.Column(db.Text)
    category = db.Column(db.String(100))
    tags = db.Column(db.Text)  # JSON array of tags
    ingredients = db.Column(db.Text)  # JSON array of ingredient objects with health colors
    nutrition_info = db.Column(db.Text)  # Enhanced nutritional information
    health_score = db.Column(db.Integer)
    processed_level = db.Column(db.Integer)
    price = db.Column(db.Float)
    quantity = db.Column(db.String(50))  # e.g., "500g", "1L", "pack of 5"
    price_per_unit = db.Column(db.Float)  # Auto-calculated
    image_url = db.Column(db.String(500))
    serving_size = db.Column(db.String(50))
    serving_size_unit = db.Column(db.String(20))
    upc = db.Column(db.String(50))
    data_source = db.Column(db.String(50))
    
    # Advanced product insights
    healthier_alternatives = db.Column(db.Text)  # JSON array of alternative product IDs
    allergy_info = db.Column(db.Text)  # JSON array of allergy warnings
    shelf_life = db.Column(db.String(100))  # e.g., "6 months", "1 year"
    storage_instructions = db.Column(db.Text)
    country_of_origin = db.Column(db.String(100))
    
    last_updated = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user_products = db.relationship('UserProduct', backref='product', lazy='dynamic', cascade='all, delete-orphan')
    
    def to_dict(self):
        ingredients = self.ingredients
        try:
            if ingredients:
                ingredients = json.loads(ingredients)
        except (TypeError, json.JSONDecodeError):
            ingredients = self.ingredients

        return {
            'id': self.id,
            'barcode': self.barcode,
            'fdc_id': self.fdc_id,
            'name': self.name,
            'brand': self.brand,
            'description': self.description,
            'category': self.category,
            'tags': json.loads(self.tags) if self.tags else [],
            'ingredients': ingredients,
            'nutrition_info': json.loads(self.nutrition_info) if self.nutrition_info else {},
            'health_score': self.health_score,
            'processed_level': self.processed_level,
            'price': self.price,
            'quantity': self.quantity,
            'price_per_unit': self.price_per_unit,
            'image_url': self.image_url,
            'serving_size': self.serving_size,
            'serving_size_unit': self.serving_size_unit,
            'upc': self.upc,
            'data_source': self.data_source,
            'healthier_alternatives': json.loads(self.healthier_alternatives) if self.healthier_alternatives else [],
            'allergy_info': json.loads(self.allergy_info) if self.allergy_info else [],
            'shelf_life': self.shelf_life,
            'storage_instructions': self.storage_instructions,
            'country_of_origin': self.country_of_origin,
            'last_updated': self.last_updated.isoformat() if self.last_updated else None
        }

class UserProduct(db.Model):
    __tablename__ = 'user_products'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('food_products.id'), nullable=False)
    is_favorite = db.Column(db.Boolean, default=False)
    is_blacklisted = db.Column(db.Boolean, default=False)
    personal_notes = db.Column(db.Text)
    custom_price = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('user_id', 'product_id'),)

class Recipe(db.Model):
    __tablename__ = 'recipes'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    instructions = db.Column(db.Text)
    prep_time = db.Column(db.Integer)
    cook_time = db.Column(db.Integer)
    servings = db.Column(db.Integer, default=1)
    difficulty = db.Column(db.String(20))
    cuisine = db.Column(db.String(50))
    meal_type = db.Column(db.String(30))
    diet_type = db.Column(db.String(20))
    nutrition_info = db.Column(db.Text)
    ingredients = db.Column(db.Text)
    cost = db.Column(db.Float)
    health_tags = db.Column(db.Text)
    image_url = db.Column(db.String(500))
    is_approved = db.Column(db.Boolean, default=True)
    rating = db.Column(db.Float, default=0)
    rating_count = db.Column(db.Integer, default=0)
    is_manual = db.Column(db.Boolean, default=False)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'instructions': json.loads(self.instructions) if self.instructions else [],
            'prep_time': self.prep_time,
            'cook_time': self.cook_time,
            'servings': self.servings,
            'difficulty': self.difficulty,
            'cuisine': self.cuisine,
            'meal_type': self.meal_type,
            'diet_type': self.diet_type,
            'nutrition_info': json.loads(self.nutrition_info) if self.nutrition_info else {},
            'ingredients': json.loads(self.ingredients) if self.ingredients else [],
            'cost': self.cost,
            'health_tags': json.loads(self.health_tags) if self.health_tags else [],
            'image_url': self.image_url,
            'is_approved': self.is_approved,
            'rating': self.rating,
            'rating_count': self.rating_count,
            'is_manual': self.is_manual
        }

class MealPlan(db.Model):
    __tablename__ = 'meal_plans'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(200))
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    total_cost = db.Column(db.Float)
    total_calories = db.Column(db.Integer)
    meals = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'total_cost': self.total_cost,
            'total_calories': self.total_calories,
            'meals': json.loads(self.meals) if self.meals else {},
            'is_active': self.is_active
        }

class NutritionLog(db.Model):
    __tablename__ = 'nutrition_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    meals = db.Column(db.Text)
    total_calories = db.Column(db.Integer)
    total_protein = db.Column(db.Float)
    total_carbs = db.Column(db.Float)
    total_fat = db.Column(db.Float)
    total_fiber = db.Column(db.Float)
    total_sugar = db.Column(db.Float)
    total_sodium = db.Column(db.Float)
    water_intake = db.Column(db.Float)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'date': self.date.isoformat() if self.date else None,
            'meals': json.loads(self.meals) if self.meals else {},
            'total_calories': self.total_calories,
            'total_protein': self.total_protein,
            'total_carbs': self.total_carbs,
            'total_fat': self.total_fat,
            'total_fiber': self.total_fiber,
            'total_sugar': self.total_sugar,
            'total_sodium': self.total_sodium,
            'water_intake': self.water_intake,
            'notes': self.notes
        }

class ShoppingList(db.Model):
    __tablename__ = 'shopping_lists'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(200))
    items = db.Column(db.Text)
    total_cost = db.Column(db.Float)
    is_ordered = db.Column(db.Boolean, default=False)
    order_provider = db.Column(db.String(50))
    order_id = db.Column(db.String(100))
    is_completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'items': json.loads(self.items) if self.items else [],
            'total_cost': self.total_cost,
            'is_ordered': self.is_ordered,
            'order_provider': self.order_provider,
            'order_id': self.order_id,
            'is_completed': self.is_completed
        }

class CityPriceMultiplier(db.Model):
    __tablename__ = 'city_price_multipliers'
    
    id = db.Column(db.Integer, primary_key=True)
    state = db.Column(db.String(50), nullable=False)
    city = db.Column(db.String(50), nullable=False)
    multiplier = db.Column(db.Float, default=1.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'state': self.state,
            'city': self.city,
            'multiplier': self.multiplier
        }

class HealthQuote(db.Model):
    __tablename__ = 'health_quotes'
    
    id = db.Column(db.Integer, primary_key=True)
    quote = db.Column(db.Text, nullable=False)
    author = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'quote': self.quote,
            'author': self.author
        }

class SystemSettings(db.Model):
    __tablename__ = 'system_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False)
    value = db.Column(db.Text)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Notification(db.Model):
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type = db.Column(db.String(50))
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'message': self.message,
            'type': self.type,
            'is_read': self.is_read,
            'created_at': self.created_at.isoformat()
        }

class InventoryItem(db.Model):
    __tablename__ = 'inventory_items'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('food_products.id'), nullable=False)
    quantity = db.Column(db.Float, nullable=False, default=0)
    unit = db.Column(db.String(20), nullable=False, default='pieces')
    min_threshold = db.Column(db.Float, default=1)
    expiry_date = db.Column(db.Date)
    location = db.Column(db.String(100))  # e.g., "Fridge", "Pantry", "Freezer"
    notes = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', overlaps="inventory_items")
    product = db.relationship('FoodProduct', backref='inventory_items')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'product_id': self.product_id,
            'product': self.product.to_dict() if self.product else None,
            'quantity': self.quantity,
            'unit': self.unit,
            'min_threshold': self.min_threshold,
            'expiry_date': self.expiry_date.isoformat() if self.expiry_date else None,
            'location': self.location,
            'notes': self.notes,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class InventoryAlert(db.Model):
    __tablename__ = 'inventory_alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    inventory_item_id = db.Column(db.Integer, db.ForeignKey('inventory_items.id'), nullable=True)
    alert_type = db.Column(db.String(50), nullable=False)  # 'low_stock', 'expiring_soon', 'expired'
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    is_resolved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', overlaps="inventory_alerts")
    inventory_item = db.relationship('InventoryItem', backref='alerts')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'inventory_item_id': self.inventory_item_id,
            'inventory_item': self.inventory_item.to_dict() if self.inventory_item else None,
            'alert_type': self.alert_type,
            'message': self.message,
            'is_read': self.is_read,
            'is_resolved': self.is_resolved,
            'created_at': self.created_at.isoformat()
        }

class BarcodeScan(db.Model):
    __tablename__ = 'barcode_scans'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)  # Can be null for anonymous scans
    barcode = db.Column(db.String(100), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('food_products.id'), nullable=True)
    scan_type = db.Column(db.String(50), nullable=False)  # 'product_lookup', 'inventory_add', 'admin_add'
    success = db.Column(db.Boolean, default=False)
    error_message = db.Column(db.Text)
    scanned_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', overlaps="barcode_scans")
    product = db.relationship('FoodProduct', backref='barcode_scans')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'barcode': self.barcode,
            'product_id': self.product_id,
            'product': self.product.to_dict() if self.product else None,
            'scan_type': self.scan_type,
            'success': self.success,
            'error_message': self.error_message,
            'scanned_at': self.scanned_at.isoformat()
        }


class Discount(db.Model):
    __tablename__ = 'discounts'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    code = db.Column(db.String(50), unique=True, nullable=False)
    discount_type = db.Column(db.String(20), nullable=False, default='percentage')  # 'percentage' or 'fixed'
    discount_value = db.Column(db.Float, nullable=False)
    min_amount = db.Column(db.Float, default=0)
    max_discount = db.Column(db.Float, default=0)
    applicable_items = db.Column(db.String(50), default='all')
    start_date = db.Column(db.DateTime)
    expiry_date = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    usage_count = db.Column(db.Integer, default=0)
    max_usage = db.Column(db.Integer, default=0)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    creator = db.relationship('User', foreign_keys=[created_by])
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'code': self.code,
            'discount_type': self.discount_type,
            'discount_value': self.discount_value,
            'min_amount': self.min_amount,
            'max_discount': self.max_discount,
            'applicable_items': self.applicable_items,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'expiry_date': self.expiry_date.isoformat() if self.expiry_date else None,
            'is_active': self.is_active,
            'usage_count': self.usage_count,
            'max_usage': self.max_usage
        }
    
    def is_valid(self):
        """Check if discount is currently valid"""
        if not self.is_active:
            return False
        now = datetime.utcnow()
        if self.start_date and now < self.start_date:
            return False
        if self.expiry_date and now > self.expiry_date:
            return False
        if self.max_usage > 0 and self.usage_count >= self.max_usage:
            return False
        return True
    
    def calculate_discount(self, subtotal):
        """Calculate discount amount for given subtotal"""
        if not self.is_valid():
            return 0
        if self.min_amount and subtotal < self.min_amount:
            return 0
        
        if self.discount_type == 'percentage':
            amount = subtotal * (self.discount_value / 100)
        else:
            amount = self.discount_value
        
        if self.max_discount > 0:
            amount = min(amount, self.max_discount)
        
        return round(amount, 2)

# Helper Functions
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            current_user_id = int(int(get_jwt_identity()))
            user = User.query.get(current_user_id)
            if not user or not user.is_admin:
                return jsonify({'message': 'Admin access required'}), 403
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({'message': 'Authentication required'}), 401
    return decorated_function

def user_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({'message': 'Authentication required'}), 401
    return decorated_function

def calculate_bmr(weight, height, age, gender):
    """Calculate Basal Metabolic Rate using Mifflin-St Jeor Equation"""
    if gender and gender.lower() == 'male':
        return 10 * weight + 6.25 * height - 5 * age + 5
    else:
        return 10 * weight + 6.25 * height - 5 * age - 161

def calculate_daily_calories(bmr, activity_level, health_goal):
    """Calculate daily calorie needs based on activity level and health goal"""
    activity_multipliers = {
        'sedentary': 1.2,
        'light': 1.375,
        'moderate': 1.55,
        'active': 1.725,
        'very_active': 1.9
    }
    
    goal_adjustments = {
        'weight_loss': -500,
        'muscle_gain': 300,
        'balanced': 0,
        'heart_friendly': -200
    }
    
    tdee = bmr * activity_multipliers.get(activity_level, 1.2)
    daily_calories = tdee + goal_adjustments.get(health_goal, 0)
    
    return max(1200, daily_calories)

def get_city_price_multiplier(state, city):
    """Get price multiplier for a specific city"""
    if not state or not city:
        return 1.0
        
    multiplier = CityPriceMultiplier.query.filter_by(state=state, city=city).first()
    raw = multiplier.multiplier if multiplier else 1.0
    # Keep multiplier within realistic affordability bounds.
    return max(0.85, min(1.25, float(raw)))

def calculate_health_score(nutrition_info, ingredients, processed_level):
    """Calculate health score based on nutrition, ingredients, and processing level"""
    score = 50  # Base score
    
    # Nutrition factors
    if nutrition_info:
        # Lower sugar and sodium increase score
        sugar = nutrition_info.get('sugars', 0)
        sodium = nutrition_info.get('sodium', 0)
        
        if sugar < 5:
            score += 15
        elif sugar < 10:
            score += 10
        elif sugar < 20:
            score += 5
            
        if sodium < 100:
            score += 15
        elif sodium < 200:
            score += 10
        elif sodium < 400:
            score += 5
        
        # Higher protein and fiber increase score
        protein = nutrition_info.get('protein', 0)
        fiber = nutrition_info.get('fiber', 0)
        
        if protein > 10:
            score += 10
        elif protein > 5:
            score += 5
            
        if fiber > 5:
            score += 10
        elif fiber > 2:
            score += 5
    
    # Processing level factor (lower is better)
    if processed_level:
        score += (5 - processed_level) * 5
    
    # Ingredients factor
    if ingredients:
        # Check for harmful ingredients
        harmful_ingredients = [
            'high fructose corn syrup', 'hydrogenated oil', 'msg',
            'artificial flavor', 'artificial sweetener', 'sodium nitrate'
        ]
        ingredients_lower = ingredients.lower()
        
        for harmful in harmful_ingredients:
            if harmful in ingredients_lower:
                score -= 10
    
    return max(1, min(100, score))

def get_random_health_quotes():
    """Get random health quotes for display"""
    quotes = HealthQuote.query.filter_by(is_active=True).all()
    return [quote.to_dict() for quote in quotes]

def get_nutrient_name_mapping():
    """Mapping of USDA nutrient names to standardized names"""
    return {
        'Energy': 'calories',
        'Protein': 'protein',
        'Total lipid (fat)': 'fat',
        'Carbohydrate, by difference': 'carbs',
        'Fiber, total dietary': 'fiber',
        'Sugars, total including NLEA': 'sugars',
        'Sodium, Na': 'sodium',
        'Cholesterol': 'cholesterol',
        'Fatty acids, total saturated': 'saturated_fat',
        'Fatty acids, total monounsaturated': 'monounsaturated_fat',
        'Fatty acids, total polyunsaturated': 'polyunsaturated_fat',
        'Vitamin C, total ascorbic acid': 'vitamin_c',
        'Calcium, Ca': 'calcium',
        'Iron, Fe': 'iron',
        'Potassium, K': 'potassium',
        'Vitamin D (D2 + D3)': 'vitamin_d'
    }

def normalize_nutrition_data(usda_nutrients):
    """Normalize USDA nutrition data to our standard format"""
    nutrient_mapping = get_nutrient_name_mapping()
    normalized = {}
    
    for nutrient in usda_nutrients:
        nutrient_name = nutrient.get('nutrientName', '')
        nutrient_value = nutrient.get('value', 0)
        unit_name = nutrient.get('unitName', '')
        
        # Map to our standard name
        for usda_name, standard_name in nutrient_mapping.items():
            if usda_name in nutrient_name:
                # Convert to standard units
                if standard_name == 'sodium' and unit_name == 'mg':
                    normalized[standard_name] = nutrient_value
                elif standard_name in ['protein', 'carbs', 'fat', 'fiber'] and unit_name == 'g':
                    normalized[standard_name] = nutrient_value
                elif standard_name == 'calories' and unit_name == 'kcal':
                    normalized[standard_name] = nutrient_value
                elif standard_name == 'cholesterol' and unit_name == 'mg':
                    normalized[standard_name] = nutrient_value
                else:
                    normalized[standard_name] = nutrient_value
                break
    
    return normalized


def normalize_ingredients_data(ingredients_value):
    """Normalize ingredient data to JSON-friendly structure"""
    if ingredients_value is None:
        return ''

    if isinstance(ingredients_value, str):
        stripped = ingredients_value.strip()
        if not stripped:
            return ''
        try:
            return json.dumps(json.loads(stripped))
        except json.JSONDecodeError:
            return stripped

    if isinstance(ingredients_value, list):
        normalized = []
        level_map = {
            'green': 'safe',
            'safe': 'safe',
            'yellow': 'moderate',
            'moderate': 'moderate',
            'amber': 'moderate',
            'red': 'harmful',
            'harmful': 'harmful',
            'caution': 'harmful',
            'avoid': 'harmful',
            'limit': 'harmful'
        }
        for item in ingredients_value:
            if isinstance(item, dict):
                name = item.get('name') or item.get('ingredient') or ''
                name = str(name).strip()
                if not name:
                    continue
                raw_level = str(item.get('safety_level', item.get('color_code', ''))).strip().lower()
                safety_level = level_map.get(raw_level, '')
                if not safety_level:
                    # Default to moderate when no explicit valid mapping is provided
                    safety_level = 'moderate'
                normalized.append({
                    'name': name,
                    'safety_level': safety_level
                })
            else:
                value = str(item).strip()
                if value:
                    normalized.append({'name': value, 'safety_level': 'moderate'})
        if not normalized:
            return ''
        return json.dumps(normalized)

    return str(ingredients_value)


def normalize_barcode(value):
    """Normalize barcode input/storage for consistent lookups."""
    if value is None:
        return ''
    return re.sub(r'[^0-9A-Za-z]', '', str(value)).strip().upper()


ADMIN_PRODUCT_SOURCES = ('manual', 'admin_barcode_scan', 'bulk_import')


def find_admin_product_by_barcode(raw_barcode):
    """Find admin-catalog product by exact or normalized barcode value."""
    normalized = normalize_barcode(raw_barcode)
    if not normalized:
        return None, normalized

    product = FoodProduct.query.filter(
        FoodProduct.barcode == normalized,
        FoodProduct.data_source.in_(ADMIN_PRODUCT_SOURCES)
    ).order_by(desc(FoodProduct.updated_at), desc(FoodProduct.id)).first()
    if product:
        return product, normalized

    normalized_db_barcode = func.upper(
        func.replace(
            func.replace(
                func.replace(FoodProduct.barcode, ' ', ''),
                '-',
                ''
            ),
            '.',
            ''
        )
    )
    product = FoodProduct.query.filter(
        normalized_db_barcode == normalized,
        FoodProduct.data_source.in_(ADMIN_PRODUCT_SOURCES)
    ).order_by(desc(FoodProduct.updated_at), desc(FoodProduct.id)).first()
    return product, normalized


def find_product_by_barcode(raw_barcode):
    """Find product by exact or normalized barcode value."""
    normalized = normalize_barcode(raw_barcode)
    if not normalized:
        return None, normalized

    product = FoodProduct.query.filter_by(barcode=normalized).first()
    if product:
        return product, normalized

    normalized_db_barcode = func.upper(
        func.replace(
            func.replace(
                func.replace(FoodProduct.barcode, ' ', ''),
                '-',
                ''
            ),
            '.',
            ''
        )
    )
    product = FoodProduct.query.filter(normalized_db_barcode == normalized).first()
    return product, normalized


def coerce_float(value, default=0.0):
    """Safely parse numeric values that may arrive as strings."""
    try:
        if value is None:
            return float(default)
        if isinstance(value, str):
            cleaned = value.strip().replace(',', '')
            if not cleaned:
                return float(default)
            return float(cleaned)
        return float(value)
    except (TypeError, ValueError):
        return float(default)

def coerce_dict(value, default=None):
    """Safely parse values that should be JSON objects/dicts."""
    if default is None:
        default = {}
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        stripped = value.strip()
        if not stripped:
            return dict(default)
        try:
            parsed = json.loads(stripped)
            return parsed if isinstance(parsed, dict) else dict(default)
        except (TypeError, ValueError, json.JSONDecodeError):
            return dict(default)
    return dict(default)


def normalize_inventory_unit(unit_value):
    """Normalize incoming units to a consistent set."""
    unit = str(unit_value or '').strip().lower()
    mapping = {
        'kgs': 'kg', 'kilogram': 'kg', 'kilograms': 'kg',
        'grams': 'g', 'gm': 'g', 'gms': 'g',
        'litre': 'l', 'litres': 'l', 'liter': 'l', 'liters': 'l',
        'millilitre': 'ml', 'millilitres': 'ml', 'milliliter': 'ml', 'milliliters': 'ml',
        'piece': 'pieces', 'pcs': 'pieces', 'pc': 'pieces', 'nos': 'pieces', 'units': 'pieces'
    }
    if unit in mapping:
        return mapping[unit]
    return unit if unit else 'pieces'


def normalize_inventory_quantity(quantity, unit):
    """Convert compatible units to base units for deduplication."""
    qty = coerce_float(quantity, 0)
    norm_unit = normalize_inventory_unit(unit)
    if norm_unit == 'kg':
        return qty * 1000.0, 'g'
    if norm_unit == 'l':
        return qty * 1000.0, 'ml'
    return qty, norm_unit


def resolve_healthier_alternatives(alternative_values):
    """Resolve alternative ids/names to display-friendly objects."""
    if not alternative_values:
        return []

    parsed = alternative_values
    if isinstance(alternative_values, str):
        try:
            parsed = json.loads(alternative_values)
        except json.JSONDecodeError:
            parsed = [alternative_values]

    if not isinstance(parsed, list):
        parsed = [parsed]

    resolved = []
    for alt in parsed:
        if isinstance(alt, int):
            product = FoodProduct.query.get(alt)
            if product:
                resolved.append({
                    'id': product.id,
                    'name': product.name,
                    'brand': product.brand,
                    'health_score': product.health_score
                })
        elif isinstance(alt, str):
            value = alt.strip()
            if value:
                resolved.append({'name': value})
        elif isinstance(alt, dict):
            item = dict(alt)
            product_id = item.get('product_id') or item.get('id')
            if product_id:
                try:
                    product = FoodProduct.query.filter(
                        FoodProduct.id == int(product_id),
                        FoodProduct.data_source.in_(ADMIN_PRODUCT_SOURCES)
                    ).first()
                except Exception:
                    product = None
                if product:
                    item.setdefault('id', product.id)
                    item.setdefault('product_id', product.id)
                    item.setdefault('name', product.name)
                    item.setdefault('brand', product.brand)
                    item.setdefault('image_url', product.image_url or '')
                    item.setdefault('health_score', product.health_score)
            resolved.append(item)
    return resolved


def generate_alternative_products(product, limit=5):
    """Generate healthier alternative products"""
    if not product:
        return []
    
    # Get admin-catalog products with higher health score in similar category
    alternatives = FoodProduct.query.filter(
        FoodProduct.category == product.category,
        FoodProduct.health_score > product.health_score,
        FoodProduct.id != product.id,
        FoodProduct.data_source.in_(ADMIN_PRODUCT_SOURCES)
    ).order_by(desc(FoodProduct.health_score)).limit(limit).all()
    
    result = []
    for alt in alternatives:
        result.append(ProductAlternative(
            id=alt.id,
            name=alt.name,
            brand=alt.brand,
            price=alt.price,
            health_score=alt.health_score,
            image_url=alt.image_url
        ))
    
    return result


def compute_product_health_score(nutrition_info, ingredients):
    """Compute health score (0-100) using nutrition and ingredient risk levels."""
    score = 70
    try:
        info = nutrition_info or {}
        sugar = float(info.get('sugar', info.get('sugars', 0)) or 0)
        sodium = float(info.get('sodium', 0) or 0)
        fiber = float(info.get('fiber', 0) or 0)
        protein = float(info.get('protein', 0) or 0)

        if sugar > 15:
            score -= 15
        elif sugar > 8:
            score -= 8
        if sodium > 600:
            score -= 15
        elif sodium > 350:
            score -= 8
        if fiber >= 5:
            score += 8
        elif fiber >= 3:
            score += 4
        if protein >= 12:
            score += 6
        elif protein >= 7:
            score += 3

        for ing in (ingredients if isinstance(ingredients, list) else []):
            if not isinstance(ing, dict):
                continue
            lvl = str(ing.get('safety_level', '')).lower()
            if lvl == 'harmful':
                score -= 8
            elif lvl == 'moderate':
                score -= 2
            elif lvl == 'safe':
                score += 1
    except Exception:
        pass

    return max(0, min(100, int(round(score))))

def get_recipe_variety_factor(recipe_id, used_recipes, date):
    """Calculate variety factor for recipe selection"""
    if recipe_id not in used_recipes:
        return 1.0
    
    last_used = used_recipes[recipe_id]
    days_since_last = (date - last_used).days
    
    if days_since_last >= app.config['MEAL_PLAN_VARIETY_DAYS']:
        return 1.0
    else:
        return 0.0  # Prevent repetition inside the configured variety window

def get_meal_plan_variety_score(meal_plan, user_preferences):
    """Calculate variety score for a meal plan"""
    if not meal_plan or not meal_plan.meals:
        return 0
    
    meals = json.loads(meal_plan.meals)
    variety_score = 0
    recipe_variety = {}
    
    # Track recipes used
    for date, day_meals in meals.items():
        for meal_type, meal_data in day_meals.items():
            if 'id' in meal_data:
                recipe_id = meal_data['id']
                if recipe_id not in recipe_variety:
                    recipe_variety[recipe_id] = 0
                recipe_variety[recipe_id] += 1
    
    # Calculate variety score based on unique recipes
    unique_recipes = len(recipe_variety)
    total_meals = sum(len(day_meals) for day_meals in meals.values())
    
    if total_meals > 0:
        variety_score = unique_recipes / total_meals
    
    return variety_score

# USDA API Integration
class USDAFoodDataCentral:
    """Integration with USDA FoodData Central API"""
    
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.nal.usda.gov/fdc/v1"
        self.cache_ttl = 86400  # 24 hours
    
    def search_foods(self, query, page=1, page_size=20):
        """Search for foods in USDA database"""
        try:
            params = {
                "query": query,
                "pageSize": page_size,
                "pageNumber": page,
                "api_key": self.api_key
            }
            
            response = requests.get(
                f"{self.base_url}/foods/search",
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                app.logger.error(f"USDA API error: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            app.logger.error(f"Error searching USDA foods: {str(e)}")
            return None
    
    def get_food_details(self, fdc_id):
        """Get detailed information about a food item"""
        try:
            params = {"api_key": self.api_key}
            
            response = requests.get(
                f"{self.base_url}/food/{fdc_id}",
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                app.logger.error(f"USDA API error: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            app.logger.error(f"Error getting USDA food details: {str(e)}")
            return None
    
    def search_by_barcode(self, barcode):
        """Search for food by barcode/GTIN UPC"""
        try:
            # First try direct search with barcode
            search_result = self.search_foods(barcode, page_size=5)
            
            if search_result and search_result.get('foods'):
                # Check if any of the results match the barcode exactly
                for food in search_result['foods']:
                    if food.get('gtinUpc') == barcode:
                        return food
                
                # If no exact match, return the first result as a potential match
                return search_result['foods'][0]
            
            return None
        except Exception as e:
            app.logger.error(f"Error searching USDA by barcode: {str(e)}")
            return None
    
    def process_usda_food(self, usda_food):
        """Process USDA food data into our format"""
        if not usda_food:
            return None
        
        # Extract basic information
        fdc_id = usda_food.get('fdcId')
        description = usda_food.get('description', 'Unknown Product')
        brand_owner = usda_food.get('brandOwner', '')
        food_category = usda_food.get('foodCategory', '')
        ingredients = usda_food.get('ingredients', '')
        
        # Extract nutrition information
        nutrition_info = {}
        if 'foodNutrients' in usda_food:
            nutrition_info = normalize_nutrition_data(usda_food['foodNutrients'])
        
        # Calculate health score
        processed_level = 3  # Default processing level
        if 'ingredients' in usda_food and usda_food['ingredients']:
            # Try to determine processing level from ingredients
            ingredients_list = usda_food['ingredients'].lower()
            if any(term in ingredients_list for term in ['organic', 'whole', 'raw']):
                processed_level = 1
            elif any(term in ingredients_list for term in ['processed', 'refined', 'hydrogenated']):
                processed_level = 4
        
        health_score = calculate_health_score(nutrition_info, ingredients, processed_level)
        
        # Get serving size information
        serving_size = '100g'
        serving_size_unit = 'g'
        if 'servingSize' in usda_food:
            serving_size = usda_food['servingSize']
        if 'servingSizeUnit' in usda_food:
            serving_size_unit = usda_food['servingSizeUnit']
        
        return {
            'fdc_id': fdc_id,
            'name': description,
            'brand': brand_owner,
            'category': food_category,
            'ingredients': ingredients,
            'nutrition_info': nutrition_info,
            'health_score': health_score,
            'processed_level': processed_level,
            'serving_size': serving_size,
            'serving_size_unit': serving_size_unit,
            'data_source': 'usda'
        }

# Initialize USDA client
usda_client = USDAFoodDataCentral(app.config['USDA_API_KEY'])

# API Routes - Authentication
@app.route('/api/register', methods=['POST'])
def register():
    """User registration endpoint"""
    data = request.get_json()
    
    # Validate input
    if not data or not data.get('username') or not data.get('email') or not data.get('password'):
        return jsonify({'message': 'Missing required fields'}), 400
    
    # Validate email format
    email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_regex, data['email']):
        return jsonify({'message': 'Invalid email format'}), 400
    
    # Validate password strength
    password = data['password']
    if len(password) < 8:
        return jsonify({'message': 'Password must be at least 8 characters long'}), 400
    
    # Check if user already exists
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'message': 'Username already exists'}), 409
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'Email already exists'}), 409
    
    try:
        # Create new user
        user = User(
            username=data['username'],
            email=data['email']
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # Create user profile with default values
        profile = UserProfile(
            user_id=user.id,
            activity_level='moderate',
            diet_preferences='veg',
            health_goal='balanced'
        )
        db.session.add(profile)
        db.session.commit()
        
        # Create welcome notification
        create_notification(
            user.id,
            'Welcome to HealthyMeal!',
            'Thank you for registering. Complete your profile to get personalized meal plans and recommendations.'
        )
        
        # Create access token
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'message': 'User registered successfully',
            'access_token': access_token,
            'user': user.to_dict(include_sensitive=True)
        }), 201
    
    except SQLAlchemyError as e:
        db.session.rollback()
        app.logger.error(f"Database error during registration: {str(e)}")
        return jsonify({'message': 'Registration failed due to a database error'}), 500

@app.route('/api/login', methods=['POST'])
def login():
    """User login endpoint with role-based authentication"""
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'message': 'Missing username or password'}), 400
    
    # Get selected role from request (optional - will auto-detect based on user)
    selected_role = data.get('role', None)
    
    try:
        user = User.query.filter_by(username=data['username']).first()
        
        if not user:
            return jsonify({'message': 'Invalid username or password'}), 401
        
        # Role-based access validation
        if selected_role == 'admin' and not user.is_admin:
            return jsonify({'message': 'Admin access required. Please login as a regular user.'}), 403
        if selected_role == 'user' and user.is_admin:
            return jsonify({'message': 'Admin account must login with admin role selected.'}), 403

        # Check if account is locked
        if user.is_locked():
            return jsonify({
                'message': f'Account locked. Try again after {user.locked_until.strftime("%Y-%m-%d %H:%M:%S")}'
            }), 423
        
        # Check password
        if not user.check_password(data['password']):
            # Increment login attempts
            user.login_attempts += 1
            
            # Lock account if max attempts reached
            if user.login_attempts >= app.config['MAX_LOGIN_ATTEMPTS']:
                user.locked_until = datetime.utcnow() + timedelta(minutes=app.config['LOCKOUT_DURATION'])
                db.session.commit()
                return jsonify({
                    'message': f'Account locked due to too many failed attempts. Try again after {user.locked_until.strftime("%Y-%m-%d %H:%M:%S")}'
                }), 423
            
            db.session.commit()
            return jsonify({'message': 'Invalid username or password'}), 401
        
        # Reset login attempts on successful login
        user.login_attempts = 0
        user.locked_until = None
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # Create access token
        access_token = create_access_token(identity=str(user.id))
        
        # Determine effective role
        effective_role = 'admin' if user.is_admin else 'user'
        
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'user': user.to_dict(include_sensitive=True),
            'role': effective_role
        })
    
    except SQLAlchemyError as e:
        db.session.rollback()
        app.logger.error(f"Database error during login: {str(e)}")
        return jsonify({'message': 'Login failed due to a database error'}), 500

@app.route('/api/logout', methods=['POST'])
@jwt_required()
def logout():
    """User logout endpoint"""
    # In a stateless JWT setup, logout is handled client-side
    # But we can add token blacklisting if needed
    return jsonify({'message': 'Logout successful'})

@app.route('/api/forgot-password', methods=['POST'])
def forgot_password():
    """Request password reset"""
    data = request.get_json()
    
    if not data or not data.get('email'):
        return jsonify({'message': 'Email is required'}), 400
    
    try:
        user = User.query.filter_by(email=data['email']).first()
        
        if not user:
            # Don't reveal if email exists or not for security
            return jsonify({'message': 'If the email exists, a password reset link has been sent'}), 200
        
        # Generate reset token
        reset_token = str(uuid.uuid4())
        user.reset_token = reset_token
        user.reset_token_expires = datetime.utcnow() + timedelta(hours=1)
        db.session.commit()
        
        # Create notification
        create_notification(
            user.id,
            'Password Reset Request',
            f'A password reset was requested for your account. If this was not you, please ignore this message.'
        )
        
        # In a real application, send email with reset link
        # For now, we'll just return success
        
        return jsonify({'message': 'If the email exists, a password reset link has been sent'}), 200
    
    except SQLAlchemyError as e:
        db.session.rollback()
        app.logger.error(f"Database error during password reset: {str(e)}")
        return jsonify({'message': 'Password reset failed due to a database error'}), 500

@app.route('/api/reset-password', methods=['POST'])
def reset_password():
    """Reset password with token"""
    data = request.get_json()
    
    if not data or not data.get('token') or not data.get('password'):
        return jsonify({'message': 'Token and password are required'}), 400
    
    # Validate password strength
    password = data['password']
    if len(password) < 8:
        return jsonify({'message': 'Password must be at least 8 characters long'}), 400
    
    try:
        user = User.query.filter_by(reset_token=data['token']).first()
        
        if not user or not user.reset_token_expires or user.reset_token_expires < datetime.utcnow():
            return jsonify({'message': 'Invalid or expired reset token'}), 400
        
        # Reset password
        user.set_password(password)
        user.reset_token = None
        user.reset_token_expires = None
        user.login_attempts = 0
        user.locked_until = None
        db.session.commit()
        
        # Create notification
        create_notification(
            user.id,
            'Password Reset Successful',
            'Your password has been successfully reset. If this was not you, please contact support immediately.'
        )
        
        return jsonify({'message': 'Password reset successful'}), 200
    
    except SQLAlchemyError as e:
        db.session.rollback()
        app.logger.error(f"Database error during password reset: {str(e)}")
        return jsonify({'message': 'Password reset failed due to a database error'}), 500

# API Routes - User Profile
@app.route('/api/profile', methods=['GET', 'PUT'])
@jwt_required()
def profile():
    """Get or update user profile"""
    user_id = int(int(get_jwt_identity()))
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'message': 'User not found'}), 404
    
    if request.method == 'GET':
        return jsonify(user.to_dict(include_sensitive=True))
    
    # PUT method - update profile
    data = request.get_json()
    
    try:
        # Update user profile
        if not user.profile:
            user.profile = UserProfile(user_id=user_id)
        
        profile = user.profile
        
        # Update fields if provided
        if 'height' in data:
            profile.height = float(data['height']) if data['height'] else None
        if 'weight' in data:
            profile.weight = float(data['weight']) if data['weight'] else None
        if 'age' in data:
            profile.age = int(data['age']) if data['age'] else None
        if 'gender' in data:
            profile.gender = data['gender']
        if 'activity_level' in data:
            profile.activity_level = data['activity_level']
        if 'health_conditions' in data:
            profile.health_conditions = json.dumps(data['health_conditions'])
        if 'diet_preferences' in data:
            profile.diet_preferences = data['diet_preferences']
        if 'allergies' in data:
            profile.allergies = json.dumps(data['allergies'])
        if 'state' in data:
            profile.state = data['state']
        if 'city' in data:
            profile.city = data['city']
        if 'budget' in data:
            profile.budget = float(data['budget']) if data['budget'] else None
        if 'health_goal' in data:
            profile.health_goal = data['health_goal']
        if 'preferred_cuisines' in data:
            profile.preferred_cuisines = json.dumps(data['preferred_cuisines'])
        if 'disliked_ingredients' in data:
            profile.disliked_ingredients = json.dumps(data['disliked_ingredients'])
        
        profile.updated_at = datetime.utcnow()
        db.session.commit()
        
        # Create notification
        create_notification(
            user.id,
            'Profile Updated',
            'Your profile has been successfully updated.'
        )
        
        return jsonify({
            'message': 'Profile updated successfully',
            'user': user.to_dict(include_sensitive=True)
        })
    
    except (ValueError, SQLAlchemyError) as e:
        db.session.rollback()
        app.logger.error(f"Error updating profile: {str(e)}")
        return jsonify({'message': 'Profile update failed'}), 500

@app.route('/api/notifications', methods=['GET'])
@jwt_required()
def get_notifications():
    """Get user notifications"""
    user_id = int(int(get_jwt_identity()))
    unread_only = request.args.get('unread_only', 'false').lower() == 'true'
    limit = int(request.args.get('limit', 10))
    
    notifications = get_user_notifications(user_id, unread_only, limit)
    unread_count = get_user_unread_count(user_id)
    
    return jsonify({
        'notifications': [n.to_dict() for n in notifications],
        'unread_count': unread_count
    })

@app.route('/api/notifications/<int:notification_id>/read', methods=['PUT'])
@jwt_required()
def mark_notification_read_endpoint(notification_id):
    """Mark notification as read"""
    user_id = int(int(get_jwt_identity()))
    
    if mark_notification_read(notification_id, user_id):
        return jsonify({'message': 'Notification marked as read'})
    else:
        return jsonify({'message': 'Notification not found'}), 404

@app.route('/api/admin/notifications', methods=['POST'])
@jwt_required()
@admin_required
def admin_send_notification():
    """Admin sends notification to users"""
    data = request.get_json()
    
    required_fields = ['title', 'message', 'type']
    for field in required_fields:
        if field not in data:
            return jsonify({'message': f'Missing required field: {field}'}), 400
    
    valid_types = ['info', 'warning', 'success', 'danger', 'inventory', 'health', 'recommendation']
    if data['type'] not in valid_types:
        return jsonify({'message': f'Invalid notification type. Must be one of: {", ".join(valid_types)}'}), 400
    
    try:
        user_ids = []
        if data.get('send_to_all', False):
            users = User.query.filter_by(is_admin=False).all()
            user_ids = [u.id for u in users]
        elif 'user_id' in data:
            user_ids = [data['user_id']]
        elif 'user_ids' in data:
            user_ids = data['user_ids']
        
        if not user_ids:
            return jsonify({'message': 'No users specified'}), 400
        
        notifications_created = 0
        for uid in user_ids:
            user = User.query.get(uid)
            if not user:
                continue
            
            notification = Notification(
                user_id=uid,
                title=data['title'],
                message=data['message'],
                type=data['type']
            )
            db.session.add(notification)
            notifications_created += 1
        
        db.session.commit()
        
        app.logger.info(f"Admin sent notification to {notifications_created} users")
        
        return jsonify({
            'message': f'Notification sent to {notifications_created} users',
            'notifications_count': notifications_created
        }), 201
    
    except SQLAlchemyError as e:
        db.session.rollback()
        app.logger.error(f"Database error in admin_send_notification: {str(e)}")
        return jsonify({'message': 'Failed to send notification', 'error': str(e)}), 500


@app.route('/api/product/<int:product_id>', methods=['GET'])
@jwt_required()
def get_product(product_id):
    """Get product details"""
    user_id = int(int(get_jwt_identity()))
    product = FoodProduct.query.get(product_id)
    
    if not product:
        return jsonify({'message': 'Product not found'}), 404
    
    # Check if user has this product in their list
    user_product = UserProduct.query.filter_by(
        user_id=user_id, 
        product_id=product_id
    ).first()
    
    # Get alternatives
    alternatives = generate_alternative_products(product)
    
    return jsonify({
        'product': product.to_dict(),
        'user_product': user_product.to_dict() if user_product else None,
        'alternatives': [alt.__dict__ for alt in alternatives]
    })

@app.route('/api/products', methods=['GET'])
@jwt_required()
def get_products():
    """Get products with pagination and search"""
    user_id = int(int(get_jwt_identity()))
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 20, type=int), 100)
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    min_health_score = request.args.get('min_health_score', 0, type=int)
    max_health_score = request.args.get('max_health_score', 100, type=int)
    sort_by = request.args.get('sort_by', 'name')
    sort_order = request.args.get('sort_order', 'asc')
    
    try:
        query = FoodProduct.query
        
        # Apply filters
        if search:
            query = query.filter(or_(
                FoodProduct.name.ilike(f'%{search}%'),
                FoodProduct.brand.ilike(f'%{search}%'),
                FoodProduct.category.ilike(f'%{search}%')
            ))
        
        if category:
            query = query.filter(FoodProduct.category == category)
        
        query = query.filter(
            FoodProduct.health_score >= min_health_score,
            FoodProduct.health_score <= max_health_score
        )
        
        # Apply sorting
        if sort_by == 'name':
            if sort_order == 'desc':
                query = query.order_by(desc(FoodProduct.name))
            else:
                query = query.order_by(asc(FoodProduct.name))
        elif sort_by == 'health_score':
            if sort_order == 'desc':
                query = query.order_by(desc(FoodProduct.health_score))
            else:
                query = query.order_by(asc(FoodProduct.health_score))
        elif sort_by == 'price':
            if sort_order == 'desc':
                query = query.order_by(desc(FoodProduct.price))
            else:
                query = query.order_by(asc(FoodProduct.price))
        elif sort_by == 'created_at':
            if sort_order == 'desc':
                query = query.order_by(desc(FoodProduct.created_at))
            else:
                query = query.order_by(asc(FoodProduct.created_at))
        
        # Get user products for this user
        user_products = UserProduct.query.filter_by(user_id=user_id).all()
        user_product_ids = [up.product_id for up in user_products]
        
        # Paginate
        products = query.paginate(page=page, per_page=per_page, error_out=False)
        
        # Add user_product info to each product
        result_products = []
        for product in products.items:
            product_dict = product.to_dict()
            if product.id in user_product_ids:
                user_product = next(up for up in user_products if up.product_id == product.id)
                product_dict['user_product'] = user_product.to_dict()
            else:
                product_dict['user_product'] = None
            result_products.append(product_dict)
        
        return jsonify({
            'products': result_products,
            'pagination': {
                'total': products.total,
                'pages': products.pages,
                'current_page': page,
                'per_page': per_page,
                'has_next': products.has_next,
                'has_prev': products.has_prev
            }
        })
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error getting products: {str(e)}")
        return jsonify({'message': 'Failed to retrieve products'}), 500

@app.route('/api/user-products', methods=['GET', 'POST'])
@jwt_required()
def user_products():
    """Get or update user's product list"""
    user_id = int(int(get_jwt_identity()))
    
    if request.method == 'GET':
        try:
            # Get user products with product details
            user_products = UserProduct.query.filter_by(user_id=user_id).all()
            
            result = []
            for up in user_products:
                product_dict = up.product.to_dict()
                product_dict['user_product'] = up.to_dict()
                result.append(product_dict)
            
            return jsonify({'user_products': result})
        
        except SQLAlchemyError as e:
            app.logger.error(f"Database error getting user products: {str(e)}")
            return jsonify({'message': 'Failed to retrieve user products'}), 500
    
    # POST method - add or update user product
    data = request.get_json()
    product_id = data.get('product_id')
    
    if not product_id:
        return jsonify({'message': 'Product ID is required'}), 400
    
    try:
        # Check if product exists
        product = FoodProduct.query.get(product_id)
        if not product:
            return jsonify({'message': 'Product not found'}), 404
        
        # Check if user product already exists
        user_product = UserProduct.query.filter_by(
            user_id=user_id, 
            product_id=product_id
        ).first()
        
        if not user_product:
            # Create new user product
            user_product = UserProduct(
                user_id=user_id,
                product_id=product_id
            )
            db.session.add(user_product)
        
        # Update fields
        if 'is_favorite' in data:
            user_product.is_favorite = data['is_favorite']
        if 'is_blacklisted' in data:
            user_product.is_blacklisted = data['is_blacklisted']
        if 'personal_notes' in data:
            user_product.personal_notes = data['personal_notes']
        if 'custom_price' in data:
            user_product.custom_price = float(data['custom_price']) if data['custom_price'] else None
        
        user_product.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'User product updated successfully',
            'user_product': user_product.to_dict()
        })
    
    except (ValueError, SQLAlchemyError) as e:
        db.session.rollback()
        app.logger.error(f"Error updating user product: {str(e)}")
        return jsonify({'message': 'Failed to update user product'}), 500

@app.route('/api/user-products/<int:user_product_id>', methods=['DELETE'])
@jwt_required()
def delete_user_product(user_product_id):
    """Delete user product"""
    user_id = int(int(get_jwt_identity()))
    
    try:
        user_product = UserProduct.query.filter_by(
            id=user_product_id, 
            user_id=user_id
        ).first()
        
        if not user_product:
            return jsonify({'message': 'User product not found'}), 404
        
        db.session.delete(user_product)
        db.session.commit()
        
        return jsonify({'message': 'User product deleted successfully'})
    
    except SQLAlchemyError as e:
        db.session.rollback()
        app.logger.error(f"Error deleting user product: {str(e)}")
        return jsonify({'message': 'Failed to delete user product'}), 500

def add_meal_plan_ingredients_to_inventory(user_id, meal_plan_data, duration_days, family_size):
    """Add ingredients from meal plan to user inventory with expiry dates"""
    try:
        # Collect all ingredients from the meal plan
        ingredient_quantities = {}
        
        for date, day_meals in meal_plan_data.items():
            for meal_type, meal_data in day_meals.items():
                if 'ingredients' in meal_data and meal_data['ingredients']:
                    for ingredient in meal_data['ingredients']:
                        ingredient_name = ingredient.get('name', '').lower().strip()
                        quantity = ingredient.get('quantity', 0) * family_size
                        unit = ingredient.get('unit', 'pieces')
                        
                        if ingredient_name:
                            key = f"{ingredient_name}_{unit}"
                            if key not in ingredient_quantities:
                                ingredient_quantities[key] = {
                                    'name': ingredient_name,
                                    'quantity': 0,
                                    'unit': unit
                                }
                            ingredient_quantities[key]['quantity'] += quantity
        
        # Add ingredients to inventory with expiry dates
        for ingredient_key, ingredient_data in ingredient_quantities.items():
            # Try to find existing product by name
            product = FoodProduct.query.filter(
                func.lower(FoodProduct.name).contains(ingredient_data['name'])
            ).first()
            
            if not product:
                # Create a basic product entry for the ingredient
                product = FoodProduct(
                    barcode=None,
                    name=ingredient_data['name'].title(),
                    category='Ingredients',
                    ingredients=ingredient_data['name'],
                    nutrition_info=json.dumps({}),
                    health_score=70,
                    processed_level=1,
                    price=0,
                    data_source='meal_plan_auto'
                )
                db.session.add(product)
                db.session.flush()  # Get the ID
            
            # Check if user already has this in inventory
            existing_inventory = InventoryItem.query.filter_by(
                user_id=user_id,
                product_id=product.id
            ).first()
            
            # Calculate expiry date (assume 7 days for most ingredients)
            # ALWAYS set fresh expiry date when adding from meal plan
            expiry_date = datetime.now().date() + timedelta(days=7)
            
            if existing_inventory:
                # Update existing inventory - ADD quantity and REFRESH expiry date
                existing_inventory.quantity += ingredient_data['quantity']
                # Set fresh expiry date (not max) - freshly added items should have fresh expiry
                existing_inventory.expiry_date = expiry_date
                existing_inventory.updated_at = datetime.utcnow()
            else:
                # Create new inventory item
                inventory_item = InventoryItem(
                    user_id=user_id,
                    product_id=product.id,
                    quantity=ingredient_data['quantity'],
                    unit=ingredient_data['unit'],
                    min_threshold=ingredient_data['quantity'] * 0.2,  # 20% as minimum
                    expiry_date=expiry_date,
                    location='Pantry',
                    notes=f'Added from meal plan ({duration_days} days for {family_size} people)'
                )
                db.session.add(inventory_item)
        
        db.session.commit()
        
    except Exception as e:
        app.logger.error(f"Error adding ingredients to inventory: {str(e)}")
        db.session.rollback()

# API Routes - Meal Planning
@app.route('/api/meal-plan', methods=['POST', 'GET'])
@jwt_required()
def meal_plan():
    """Create or get meal plans"""
    user_id = int(int(get_jwt_identity()))
    user = User.query.get(user_id)
    
    if not user.profile:
        return jsonify({'message': 'Please complete your profile first'}), 400
    
    if request.method == 'GET':
        try:
            # Get existing meal plans
            plans = MealPlan.query.filter_by(user_id=user_id).order_by(
                desc(MealPlan.created_at)
            ).all()
            
            return jsonify({
                'meal_plans': [plan.to_dict() for plan in plans]
            })
        
        except SQLAlchemyError as e:
            app.logger.error(f"Database error getting meal plans: {str(e)}")
            return jsonify({'message': 'Failed to retrieve meal plans'}), 500
    
    # POST method - generate new meal plan
    data = request.get_json() or {}
    try:
        duration_days = int(data.get('duration', data.get('duration_days', 7)))
    except (TypeError, ValueError):
        duration_days = 7
    try:
        family_size = int(data.get('family_size', 1))
    except (TypeError, ValueError):
        family_size = 1
    budget_override = data.get('budget_override')
    try:
        if budget_override is not None and str(budget_override).strip() != '':
            budget_override = float(budget_override)
        else:
            budget_override = None
    except (TypeError, ValueError):
        budget_override = None
    meal_preferences = data.get('meal_preferences', {}) or {}
    ensure_variety = bool(data.get('ensure_variety', True))
    
    # Validate inputs
    if duration_days not in [7, 14, 28]:
        return jsonify({'message': 'Duration must be 7, 14, or 28 days'}), 400
    
    if family_size < 1 or family_size > 10:
        return jsonify({'message': 'Family size must be between 1 and 10'}), 400
    
    try:
        # Calculate daily calorie needs
        daily_calories = 2000  # Default
        if (user.profile.height and user.profile.weight and 
            user.profile.age and user.profile.gender):
            bmr = calculate_bmr(
                user.profile.weight,
                user.profile.height,
                user.profile.age,
                user.profile.gender
            )
            daily_calories = calculate_daily_calories(
                bmr,
                user.profile.activity_level or 'moderate',
                user.profile.health_goal or 'balanced'
            )
        
        # Get city price multiplier
        price_multiplier = get_city_price_multiplier(
            user.profile.state or 'Maharashtra',
            user.profile.city or 'Mumbai'
        )
        
        # Get budget
        weekly_budget = budget_override or user.profile.budget or 2000
        daily_budget = weekly_budget / 7
        
        # Generate meal plan
        start_date = datetime.now().date()
        end_date = start_date + timedelta(days=duration_days)
        
        meal_plan_data = {}
        total_cost = 0
        total_calories = 0
        used_recipes = {}  # Track used recipes to ensure variety
        
        # Get recipes based on preferences
        recipes_query = Recipe.query.filter_by(is_approved=True)
        
        has_explicit_meal_prefs = bool(
            meal_preferences.get('cuisines') or
            meal_preferences.get('diet_types') or
            meal_preferences.get('health_tags')
        )

        # Apply saved user diet preference only when no explicit meal preference filter is provided
        if user.profile.diet_preferences and not has_explicit_meal_prefs:
            recipes_query = recipes_query.filter(Recipe.diet_type == user.profile.diet_preferences)
        
        # Apply meal preferences
        if meal_preferences.get('cuisines'):
            recipes_query = recipes_query.filter(Recipe.cuisine.in_(meal_preferences['cuisines']))
        if meal_preferences.get('diet_types'):
            recipes_query = recipes_query.filter(Recipe.diet_type.in_(meal_preferences['diet_types']))
        if meal_preferences.get('health_tags'):
            tag_filters = []
            for raw_tag in meal_preferences['health_tags']:
                tag = str(raw_tag or '').strip().lower()
                if not tag:
                    continue

                if tag == 'weight_loss':
                    tag_filters.extend([
                        Recipe.health_tags.ilike('%low_calorie%'),
                        Recipe.health_tags.ilike('%high_fiber%'),
                        Recipe.health_tags.ilike('%low_carb%')
                    ])
                elif tag == 'muscle_gain':
                    tag_filters.extend([
                        Recipe.health_tags.ilike('%high_protein%'),
                        Recipe.health_tags.ilike('%protein%')
                    ])
                elif tag == 'diabetic_friendly':
                    tag_filters.extend([
                        Recipe.health_tags.ilike('%low_sugar%'),
                        Recipe.health_tags.ilike('%low_carb%'),
                        Recipe.health_tags.ilike('%high_fiber%')
                    ])
                elif tag == 'vegan':
                    # Vegan recipes are typically stored under veg + vegan tag in this dataset
                    tag_filters.append(Recipe.health_tags.ilike('%vegan%'))
                    recipes_query = recipes_query.filter(Recipe.diet_type == 'veg')
                else:
                    tag_filters.append(Recipe.health_tags.ilike(f'%{tag}%'))
            if tag_filters:
                recipes_query = recipes_query.filter(or_(*tag_filters))
        
        if meal_preferences.get('exclude_ingredients'):
            # This is complex - for now we'll skip this filter
            pass
        
        recipes = recipes_query.all()

        # Fallback: if preference filters are too strict, gracefully widen to all approved recipes
        if not recipes and has_explicit_meal_prefs:
            recipes = Recipe.query.filter_by(is_approved=True).all()
        
        if not recipes:
            # Create sample recipes if none exist
            create_sample_recipes()
            recipes = Recipe.query.filter_by(is_approved=True).all()
            
            if not recipes:
                return jsonify({'message': 'No recipes available'}), 404
        
        # Organize recipes by meal type
        recipes_by_meal = {
            'breakfast': [r for r in recipes if r.meal_type == 'breakfast'],
            'lunch': [r for r in recipes if r.meal_type == 'lunch'],
            'dinner': [r for r in recipes if r.meal_type == 'dinner'],
            'snack': [r for r in recipes if r.meal_type == 'snack']
        }
        
        # Generate meals for each day
        current_date = start_date
        
        while current_date < end_date:
            day_meals = {}
            day_cost = 0
            day_calories = 0
            
            # For each meal type
            for meal_type in ['breakfast', 'lunch', 'dinner', 'snack']:
                available_recipes = recipes_by_meal[meal_type]
                
                if not available_recipes:
                    continue
                
                # Filter recipes based on variety requirement
                if ensure_variety:
                    filtered_recipes = []
                    for recipe in available_recipes:
                        variety_factor = get_recipe_variety_factor(recipe.id, used_recipes, current_date)
                        if variety_factor > 0.1:  # Only use if not recently used
                            filtered_recipes.append(recipe)
                    
                    # If no recipes available after filtering, use all recipes
                    if not filtered_recipes:
                        filtered_recipes = available_recipes
                else:
                    filtered_recipes = available_recipes
                
                # Select recipe with weighted random selection
                if filtered_recipes:
                    # Create weights based on variety and user preferences
                    weights = []
                    for recipe in filtered_recipes:
                        weight = 1.0
                        variety_factor = get_recipe_variety_factor(recipe.id, used_recipes, current_date)
                        if ensure_variety:
                            weight += variety_factor * 2  # Boost variety
                        
                        # Boost weight if recipe matches user preferences
                        if user.profile.diet_preferences and recipe.diet_type == user.profile.diet_preferences:
                            weight += 1.5
                        
                        if user.profile.health_goal == 'heart_friendly' and 'heart_friendly' in (recipe.health_tags or '').split(','):
                            weight += 1.0
                        
                        weights.append(weight)
                    
                    # Select recipe based on weights
                    total_weight = sum(weights)
                    if total_weight > 0:
                        normalized_weights = [w / total_weight for w in weights]
                        selected_recipe = random.choices(filtered_recipes, weights=normalized_weights, k=1)[0]
                    else:
                        selected_recipe = random.choice(filtered_recipes)
                else:
                    selected_recipe = random.choice(available_recipes)
                
                # Add to meal plan
                recipe_dict = selected_recipe.to_dict()
                day_meals[meal_type] = recipe_dict
                
                # Update tracking
                used_recipes[selected_recipe.id] = current_date
                base_recipe_cost = coerce_float(selected_recipe.cost, 35.0)
                # Normalize recipe cost so outliers don't produce unrealistic plans.
                normalized_meal_cost = min(max(base_recipe_cost, 20.0), 120.0)
                # Family scaling should be sub-linear for shared ingredients/spices/oil.
                household_factor = 1.0 + (max(family_size, 1) - 1) * 0.45
                day_cost += normalized_meal_cost * price_multiplier * household_factor
                nutrition_info = coerce_dict(getattr(selected_recipe, 'nutrition_info', {}), {})
                day_calories += coerce_float(nutrition_info.get('calories', 0), 0) * family_size
            
            meal_plan_data[current_date.isoformat()] = day_meals
            total_cost += day_cost
            total_calories += day_calories
            
            current_date += timedelta(days=1)
        
        # Check if within budget
        total_budget = daily_budget * duration_days
        budget_overrun = total_cost > total_budget
        if budget_overrun:
            # If over budget, add warning but don't modify meal plan
            # (In production, would re-generate with cheaper recipes)
            app.logger.warning(f'Meal plan total cost {total_cost} exceeds budget {total_budget}')
        
        # Create meal plan
        meal_plan = MealPlan(
            user_id=user_id,
            name=f"Meal Plan {datetime.now().strftime('%d %b %Y')}",
            start_date=start_date,
            end_date=end_date,
            total_cost=total_cost,
            total_calories=total_calories,
            meals=json.dumps(meal_plan_data)
        )
        
        db.session.add(meal_plan)
        db.session.commit()
        
        # Add ingredients to user inventory
        add_meal_plan_ingredients_to_inventory(user_id, meal_plan_data, duration_days, family_size)
        
        # Create notification
        create_notification(
            user.id,
            'Meal Plan Generated',
            f'Your {duration_days}-day meal plan has been generated successfully!'
        )
        
        return jsonify({
            'message': 'Meal plan generated successfully',
            'meal_plan': meal_plan.to_dict()
        })
    
    except SQLAlchemyError as e:
        db.session.rollback()
        app.logger.error(f"Database error generating meal plan: {str(e)}")
        return jsonify({'message': 'Failed to generate meal plan'}), 500

@app.route('/api/meal-plan/<int:plan_id>', methods=['GET'])
@jwt_required()
def get_meal_plan(plan_id):
    """Get specific meal plan"""
    user_id = int(int(get_jwt_identity()))
    meal_plan = MealPlan.query.filter_by(id=plan_id, user_id=user_id).first()
    
    if not meal_plan:
        return jsonify({'message': 'Meal plan not found'}), 404
    
    return jsonify(meal_plan.to_dict())

@app.route('/api/meal-plan/<int:plan_id>', methods=['PUT'])
@jwt_required()
def update_meal_plan(plan_id):
    """Update meal plan"""
    user_id = int(int(get_jwt_identity()))
    meal_plan = MealPlan.query.filter_by(id=plan_id, user_id=user_id).first()
    
    if not meal_plan:
        return jsonify({'message': 'Meal plan not found'}), 404
    
    data = request.get_json()
    
    try:
        if 'name' in data:
            meal_plan.name = data['name']
        
        if 'meals' in data:
            meal_plan.meals = json.dumps(data['meals'])
            
            # Recalculate total calories and cost
            meals = data['meals']
            total_calories = 0
            total_cost = 0
            
            for date, day_meals in meals.items():
                for meal_type, meal_data in day_meals.items():
                    if 'nutrition_info' in meal_data and 'calories' in meal_data['nutrition_info']:
                        total_calories += meal_data['nutrition_info']['calories']
                    
                    if 'cost' in meal_data:
                        total_cost += meal_data['cost']
            
            meal_plan.total_calories = total_calories
            meal_plan.total_cost = total_cost
        
        if 'is_active' in data:
            meal_plan.is_active = data['is_active']
        
        meal_plan.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Meal plan updated successfully',
            'meal_plan': meal_plan.to_dict()
        })
    
    except (json.JSONDecodeError, SQLAlchemyError) as e:
        db.session.rollback()
        app.logger.error(f"Error updating meal plan: {str(e)}")
        return jsonify({'message': 'Failed to update meal plan'}), 500

@app.route('/api/meal-plan/<int:plan_id>', methods=['DELETE'])
@jwt_required()
def delete_meal_plan(plan_id):
    """Delete meal plan"""
    user_id = int(int(get_jwt_identity()))
    meal_plan = MealPlan.query.filter_by(id=plan_id, user_id=user_id).first()
    
    if not meal_plan:
        return jsonify({'message': 'Meal plan not found'}), 404
    
    try:
        db.session.delete(meal_plan)
        db.session.commit()
        
        return jsonify({'message': 'Meal plan deleted successfully'})
    
    except SQLAlchemyError as e:
        db.session.rollback()
        app.logger.error(f"Error deleting meal plan: {str(e)}")
        return jsonify({'message': 'Failed to delete meal plan'}), 500

# Admin Meal Plan Routes

@app.route('/api/admin/users/<int:user_id>/meal-plans', methods=['GET'])
@jwt_required()
@admin_required
def admin_view_user_meal_plans(user_id):
    """Admin views all meal plans for a specific user"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'message': 'User not found'}), 404
        
        meal_plans = MealPlan.query.filter_by(user_id=user_id).order_by(
            desc(MealPlan.created_at)
        ).all()
        
        return jsonify({
            'message': 'Meal plans retrieved successfully',
            'user': {'id': user.id, 'username': user.username, 'email': user.email},
            'meal_plans': [plan.to_dict() for plan in meal_plans],
            'total_plans': len(meal_plans)
        })
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error getting user meal plans: {str(e)}")
        return jsonify({'message': 'Failed to retrieve meal plans', 'error': str(e)}), 500

@app.route('/api/admin/users/<int:user_id>/meal-plans/<int:plan_id>', methods=['GET', 'PUT'])
@jwt_required()
@admin_required
def admin_view_meal_plan_details(user_id, plan_id):
    """Admin views detailed meal plan with all ingredients"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'message': 'User not found'}), 404
        
        meal_plan = MealPlan.query.filter_by(id=plan_id, user_id=user_id).first()
        if not meal_plan:
            return jsonify({'message': 'Meal plan not found'}), 404

        if request.method == 'PUT':
            data = request.get_json() or {}
            try:
                if 'name' in data:
                    meal_plan.name = data['name']
                if 'meals' in data:
                    meal_plan.meals = json.dumps(data['meals'])
                if 'start_date' in data and data['start_date']:
                    meal_plan.start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
                if 'end_date' in data and data['end_date']:
                    meal_plan.end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date()
                if 'is_active' in data:
                    meal_plan.is_active = bool(data['is_active'])

                # Recalculate totals when meals are present
                if meal_plan.meals:
                    meals_obj = json.loads(meal_plan.meals)
                    total_calories = 0
                    total_cost = 0
                    for _, day_meals in meals_obj.items():
                        for _, meal_data in day_meals.items():
                            if isinstance(meal_data, dict):
                                ni = meal_data.get('nutrition_info', {})
                                total_calories += float(ni.get('calories', 0) or 0)
                                total_cost += float(meal_data.get('cost', 0) or 0)
                    meal_plan.total_calories = total_calories
                    meal_plan.total_cost = total_cost

                meal_plan.updated_at = datetime.utcnow()
                db.session.commit()
                return jsonify({'message': 'Meal plan updated successfully', 'meal_plan': meal_plan.to_dict()})
            except (ValueError, TypeError, json.JSONDecodeError, SQLAlchemyError) as e:
                db.session.rollback()
                app.logger.error(f"Error updating admin meal plan: {str(e)}")
                return jsonify({'message': 'Failed to update meal plan', 'error': str(e)}), 500
        
        # Extract all ingredients from meal plan
        meals_data = json.loads(meal_plan.meals) if meal_plan.meals else {}
        all_ingredients = []
        ingredient_set = set()
        
        for date, day_meals in meals_data.items():
            for meal_type, meal_data in day_meals.items():
                if isinstance(meal_data, dict) and 'ingredients' in meal_data:
                    for ingredient in meal_data.get('ingredients', []):
                        if ingredient:
                            ingredient_name = ingredient.get('name', '').lower().strip()
                            if ingredient_name and ingredient_name not in ingredient_set:
                                ingredient_set.add(ingredient_name)
                                all_ingredients.append(ingredient)
        
        return jsonify({
            'message': 'Meal plan details retrieved successfully',
            'user': {'id': user.id, 'username': user.username, 'email': user.email},
            'meal_plan': meal_plan.to_dict(),
            'all_ingredients': all_ingredients,
            'total_ingredients': len(all_ingredients)
        })
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error getting meal plan details: {str(e)}")
        return jsonify({'message': 'Failed to retrieve meal plan details', 'error': str(e)}), 500

@app.route('/api/admin/users/<int:user_id>/meal-plans/<int:plan_id>/add-to-inventory', methods=['POST'])
@jwt_required()
@admin_required
def admin_add_meal_plan_to_inventory(user_id, plan_id):
    """Admin adds all meal plan ingredients to user's inventory"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'message': 'User not found'}), 404
        
        meal_plan = MealPlan.query.filter_by(id=plan_id, user_id=user_id).first()
        if not meal_plan:
            return jsonify({'message': 'Meal plan not found'}), 404
        
        # Get request data for alert preferences
        data = request.get_json() or {}
        send_alerts = data.get('send_alerts', True)
        alert_types = data.get('alert_types', ['restock', 'expire', 'freshness'])
        
        # Extract meal plan data
        meals_data = json.loads(meal_plan.meals) if meal_plan.meals else {}
        
        # Add ingredients to inventory
        added_items = []
        failed_items = []
        
        ingredient_quantities = {}
        
        for date, day_meals in meals_data.items():
            for meal_type, meal_data in day_meals.items():
                if isinstance(meal_data, dict) and 'ingredients' in meal_data:
                    for ingredient in meal_data.get('ingredients', []):
                        if ingredient:
                            ingredient_name = ingredient.get('name', '').lower().strip()
                            quantity = coerce_float(ingredient.get('quantity', 1), 1)
                            unit = ingredient.get('unit', 'pieces')
                            quantity, unit = normalize_inventory_quantity(quantity, unit)
                            
                            if ingredient_name:
                                key = f"{ingredient_name}_{unit}"
                                if key not in ingredient_quantities:
                                    ingredient_quantities[key] = {
                                        'name': ingredient_name,
                                        'quantity': 0,
                                        'unit': unit
                                    }
                                ingredient_quantities[key]['quantity'] += quantity
        
        # Add to user's inventory
        for ingredient_key, ingredient_data in ingredient_quantities.items():
            try:
                # Find or create product
                product = FoodProduct.query.filter(
                    func.lower(FoodProduct.name).contains(ingredient_data['name'])
                ).first()
                
                if not product:
                    # Create product entry
                    product = FoodProduct(
                        name=ingredient_data['name'].title(),
                        category='Ingredient',
                        ingredients=ingredient_data['name'],
                        nutrition_info=json.dumps({}),
                        health_score=70,
                        processed_level=1,
                        price=0,
                        data_source='meal_plan_admin'
                    )
                    db.session.add(product)
                    db.session.flush()
                
                # Check if already in inventory
                existing_item = InventoryItem.query.filter_by(
                    user_id=user_id,
                    product_id=product.id,
                    is_active=True
                ).first()
                
                # Set expiry date to 7 days from now (fresh ingredients)
                expiry_date = datetime.utcnow().date() + timedelta(days=7)
                
                if existing_item:
                    existing_item.quantity += ingredient_data['quantity']
                    existing_item.expiry_date = expiry_date
                    existing_item.updated_at = datetime.utcnow()
                else:
                    inventory_item = InventoryItem(
                        user_id=user_id,
                        product_id=product.id,
                        quantity=ingredient_data['quantity'],
                        unit=ingredient_data['unit'],
                        min_threshold=ingredient_data['quantity'] * 0.2,
                        expiry_date=expiry_date,
                        location='Pantry',
                        notes=f'Added by admin from meal plan: {meal_plan.name}',
                        is_active=True
                    )
                    db.session.add(inventory_item)
                    db.session.flush()
                    existing_item = inventory_item
                
                added_items.append({
                    'name': ingredient_data['name'].title(),
                    'quantity': ingredient_data['quantity'],
                    'unit': ingredient_data['unit'],
                    'expiry_date': expiry_date.isoformat()
                })
                
                # Check and create alerts
                check_and_create_inventory_alerts(user_id, existing_item)
            
            except Exception as e:
                app.logger.error(f"Error adding ingredient {ingredient_key}: {str(e)}")
                failed_items.append(ingredient_key)
        
        db.session.commit()
        
        # Send alert notifications to user
        if send_alerts and added_items:
            alert_messages = []
            
            if 'freshness' in alert_types:
                alert_messages.append(f"New ingredients added to your inventory from meal plan '{meal_plan.name}': {len(added_items)} items. All items are fresh and will expire in 7 days.")
            
            if 'restock' in alert_types:
                alert_messages.append(f"Your inventory has been restocked with {len(added_items)} new ingredients from the meal plan.")
            
            for msg in alert_messages:
                alert = InventoryAlert(
                    user_id=user_id,
                    alert_type='general',
                    message=msg
                )
                db.session.add(alert)
                create_notification(user_id, 'Inventory Updated', msg, 'info')
        
        db.session.commit()
        
        app.logger.info(f"Admin added {len(added_items)} ingredients to user {user_id}'s inventory from meal plan {plan_id}")
        
        return jsonify({
            'message': 'Meal plan ingredients added to inventory successfully',
            'items_added': len(added_items),
            'items_failed': len(failed_items),
            'added_items': added_items,
            'failed_items': failed_items
        }), 201
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error adding meal plan to inventory: {str(e)}")
        db.session.rollback()
        return jsonify({'message': 'Failed to add meal plan to inventory', 'error': str(e)}), 500

# API Routes - Shopping Lists
@app.route('/api/shopping-list', methods=['POST', 'GET'])
@jwt_required()
def shopping_list():
    """Create or get shopping lists"""
    user_id = int(int(get_jwt_identity()))
    
    if request.method == 'GET':
        try:
            # Get existing shopping lists
            lists = ShoppingList.query.filter_by(user_id=user_id).order_by(
                desc(ShoppingList.created_at)
            ).all()
            
            return jsonify({
                'shopping_lists': [list.to_dict() for list in lists]
            })
        
        except SQLAlchemyError as e:
            app.logger.error(f"Database error getting shopping lists: {str(e)}")
            return jsonify({'message': 'Failed to retrieve shopping lists'}), 500
    
    # POST method - generate new shopping list
    data = request.get_json()
    meal_plan_id = data.get('meal_plan_id')
    
    if not meal_plan_id:
        return jsonify({'message': 'Meal plan ID is required'}), 400
    
    try:
        meal_plan = MealPlan.query.filter_by(id=meal_plan_id, user_id=user_id).first()
        
        if not meal_plan:
            return jsonify({'message': 'Meal plan not found'}), 404
        
        # Extract ingredients from meal plan
        meals = json.loads(meal_plan.meals) if meal_plan.meals else {}
        ingredients_dict = {}
        
        for date, day_meals in meals.items():
            for meal_type, meal_data in day_meals.items():
                if 'ingredients' in meal_data:
                    for ingredient in meal_data['ingredients']:
                        name = ingredient.get('name', '')
                        quantity = ingredient.get('quantity', 0)
                        unit = ingredient.get('unit', '')
                        
                        if not name:
                            continue
                        
                        # Aggregate quantities if same ingredient appears multiple times
                        if name in ingredients_dict:
                            existing = ingredients_dict[name]
                            if existing.get('unit') == unit:
                                existing['quantity'] += quantity
                            else:
                                # Different units, keep separate
                                new_key = f"{name} ({unit})"
                                ingredients_dict[new_key] = {
                                    'name': name,
                                    'quantity': quantity,
                                    'unit': unit,
                                    'checked': False
                                }
                        else:
                            ingredients_dict[name] = {
                                'name': name,
                                'quantity': quantity,
                                'unit': unit,
                                'checked': False
                            }
        
        # Calculate total cost
        user = User.query.get(user_id)
        
        # Create shopping list
        shopping_list = ShoppingList(
            user_id=user_id,
            name=f"Shopping List {datetime.now().strftime('%d %b %Y')}",
            items=json.dumps(list(ingredients_dict.values())),
            # Meal plan total_cost already includes city multiplier.
            total_cost=meal_plan.total_cost,
            is_ordered=False
        )
        
        db.session.add(shopping_list)
        db.session.commit()
        
        # Create notification
        create_notification(
            user.id,
            'Shopping List Generated',
            f'Your shopping list has been generated from meal plan "{meal_plan.name}"'
        )
        
        return jsonify({
            'message': 'Shopping list generated successfully',
            'shopping_list': shopping_list.to_dict()
        })
    
    except (json.JSONDecodeError, SQLAlchemyError) as e:
        db.session.rollback()
        app.logger.error(f"Error generating shopping list: {str(e)}")
        return jsonify({'message': 'Failed to generate shopping list'}), 500

@app.route('/api/shopping-list/<int:list_id>', methods=['GET', 'PUT', 'DELETE'])
@jwt_required()
def manage_shopping_list(list_id):
    """Get, update, or delete shopping list"""
    user_id = int(int(get_jwt_identity()))
    shopping_list = ShoppingList.query.filter_by(id=list_id, user_id=user_id).first()
    
    if not shopping_list:
        return jsonify({'message': 'Shopping list not found'}), 404
    
    if request.method == 'GET':
        return jsonify(shopping_list.to_dict())
    
    elif request.method == 'PUT':
        data = request.get_json()
        
        try:
            if 'name' in data:
                shopping_list.name = data['name']
            
            if 'items' in data:
                shopping_list.items = json.dumps(data['items'])
            
            if 'is_ordered' in data:
                shopping_list.is_ordered = data['is_ordered']
            
            if 'order_provider' in data:
                shopping_list.order_provider = data['order_provider']
            
            if 'order_id' in data:
                shopping_list.order_id = data['order_id']
            
            if 'is_completed' in data:
                shopping_list.is_completed = data['is_completed']
            
            shopping_list.updated_at = datetime.utcnow()
            db.session.commit()
            
            return jsonify({
                'message': 'Shopping list updated successfully',
                'shopping_list': shopping_list.to_dict()
            })
        
        except (json.JSONDecodeError, SQLAlchemyError) as e:
            db.session.rollback()
            app.logger.error(f"Error updating shopping list: {str(e)}")
            return jsonify({'message': 'Failed to update shopping list'}), 500
    
    elif request.method == 'DELETE':
        try:
            db.session.delete(shopping_list)
            db.session.commit()
            
            return jsonify({'message': 'Shopping list deleted successfully'})
        
        except SQLAlchemyError as e:
            db.session.rollback()
            app.logger.error(f"Error deleting shopping list: {str(e)}")
            return jsonify({'message': 'Failed to delete shopping list'}), 500

@app.route('/api/shopping-list/<int:list_id>/order', methods=['POST'])
@jwt_required()
def order_shopping_list(list_id):
    """Place order for shopping list"""
    user_id = int(int(get_jwt_identity()))
    data = request.get_json()
    provider = data.get('provider')  # blinkit, zepto, etc.
    
    if not provider:
        return jsonify({'message': 'Provider is required'}), 400
    
    try:
        shopping_list = ShoppingList.query.filter_by(id=list_id, user_id=user_id).first()
        
        if not shopping_list:
            return jsonify({'message': 'Shopping list not found'}), 404
        
        # In a real application, this would integrate with the provider's API
        # For now, we'll just mark it as ordered
        
        order_id = f"ORDER-{uuid.uuid4().hex[:8].upper()}"
        
        shopping_list.is_ordered = True
        shopping_list.order_provider = provider
        shopping_list.order_id = order_id
        shopping_list.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        # Create notification
        user = User.query.get(user_id)
        create_notification(
            user.id,
            'Order Placed',
            f'Your order {order_id} has been placed with {provider.capitalize()}.'
        )
        
        return jsonify({
            'message': f'Order placed successfully with {provider}',
            'order_id': order_id,
            'shopping_list': shopping_list.to_dict()
        })
    
    except SQLAlchemyError as e:
        db.session.rollback()
        app.logger.error(f"Error placing order: {str(e)}")
        return jsonify({'message': 'Failed to place order'}), 500

# API Routes - Nutrition Tracking
@app.route('/api/nutrition-log', methods=['POST', 'GET'])
@jwt_required()
def nutrition_log():
    """Create or get nutrition logs"""
    user_id = int(int(get_jwt_identity()))
    
    if request.method == 'GET':
        try:
            # Get existing nutrition logs
            logs = NutritionLog.query.filter_by(user_id=user_id).order_by(
                desc(NutritionLog.date)
            ).all()
            
            return jsonify({
                'nutrition_logs': [log.to_dict() for log in logs]
            })
        
        except SQLAlchemyError as e:
            app.logger.error(f"Database error getting nutrition logs: {str(e)}")
            return jsonify({'message': 'Failed to retrieve nutrition logs'}), 500
    
    # POST method - add new nutrition log
    data = request.get_json()
    
    if not data.get('date'):
        return jsonify({'message': 'Date is required'}), 400
    
    try:
        # Check if log for this date already exists
        existing_log = NutritionLog.query.filter_by(user_id=user_id, date=data['date']).first()
        
        if existing_log:
            # Update existing log
            log = existing_log
        else:
            # Create new log
            log = NutritionLog(user_id=user_id, date=data['date'])
        
        # Update fields
        if 'meals' in data:
            log.meals = json.dumps(data['meals'])
        
        if 'total_calories' in data:
            log.total_calories = data['total_calories']
        
        if 'total_protein' in data:
            log.total_protein = float(data['total_protein']) if data['total_protein'] else 0
        
        if 'total_carbs' in data:
            log.total_carbs = float(data['total_carbs']) if data['total_carbs'] else 0
        
        if 'total_fat' in data:
            log.total_fat = float(data['total_fat']) if data['total_fat'] else 0
        
        if 'total_fiber' in data:
            log.total_fiber = float(data['total_fiber']) if data['total_fiber'] else 0
        
        if 'total_sugar' in data:
            log.total_sugar = float(data['total_sugar']) if data['total_sugar'] else 0
        
        if 'total_sodium' in data:
            log.total_sodium = float(data['total_sodium']) if data['total_sodium'] else 0
        
        if 'water_intake' in data:
            log.water_intake = float(data['water_intake']) if data['water_intake'] else 0
        
        if 'notes' in data:
            log.notes = data['notes']
        
        log.updated_at = datetime.utcnow()
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'message': 'Nutrition log saved successfully',
            'nutrition_log': log.to_dict()
        })
    
    except (ValueError, SQLAlchemyError) as e:
        db.session.rollback()
        app.logger.error(f"Error saving nutrition log: {str(e)}")
        return jsonify({'message': 'Failed to save nutrition log'}), 500

@app.route('/api/nutrition-log/<int:log_id>', methods=['GET', 'PUT', 'DELETE'])
@jwt_required()
def manage_nutrition_log(log_id):
    """Get, update, or delete nutrition log"""
    user_id = int(int(get_jwt_identity()))
    log = NutritionLog.query.filter_by(id=log_id, user_id=user_id).first()
    
    if not log:
        return jsonify({'message': 'Nutrition log not found'}), 404
    
    if request.method == 'GET':
        return jsonify(log.to_dict())
    
    elif request.method == 'PUT':
        data = request.get_json()
        
        try:
            if 'meals' in data:
                log.meals = json.dumps(data['meals'])
            
            if 'total_calories' in data:
                log.total_calories = data['total_calories']
            
            if 'total_protein' in data:
                log.total_protein = float(data['total_protein']) if data['total_protein'] else 0
            
            if 'total_carbs' in data:
                log.total_carbs = float(data['total_carbs']) if data['total_carbs'] else 0
            
            if 'total_fat' in data:
                log.total_fat = float(data['total_fat']) if data['total_fat'] else 0
            
            if 'total_fiber' in data:
                log.total_fiber = float(data['total_fiber']) if data['total_fiber'] else 0
            
            if 'total_sugar' in data:
                log.total_sugar = float(data['total_sugar']) if data['total_sugar'] else 0
            
            if 'total_sodium' in data:
                log.total_sodium = float(data['total_sodium']) if data['total_sodium'] else 0
            
            if 'water_intake' in data:
                log.water_intake = float(data['water_intake']) if data['water_intake'] else 0
            
            if 'notes' in data:
                log.notes = data['notes']
            
            log.updated_at = datetime.utcnow()
            db.session.commit()
            
            return jsonify({
                'message': 'Nutrition log updated successfully',
                'nutrition_log': log.to_dict()
            })
        
        except (ValueError, SQLAlchemyError) as e:
            db.session.rollback()
            app.logger.error(f"Error updating nutrition log: {str(e)}")
            return jsonify({'message': 'Failed to update nutrition log'}), 500
    
    elif request.method == 'DELETE':
        try:
            db.session.delete(log)
            db.session.commit()
            
            return jsonify({'message': 'Nutrition log deleted successfully'})
        
        except SQLAlchemyError as e:
            db.session.rollback()
            app.logger.error(f"Error deleting nutrition log: {str(e)}")
            return jsonify({'message': 'Failed to delete nutrition log'}), 500

@app.route('/api/nutrition-analytics', methods=['GET'])
@jwt_required()
def nutrition_analytics():
    """Get nutrition analytics data"""
    user_id = int(int(get_jwt_identity()))
    days = request.args.get('days', 30, type=int)
    
    # Validate days
    if days < 7 or days > 365:
        return jsonify({'message': 'Days must be between 7 and 365'}), 400
    
    try:
        # Get nutrition logs for the specified period
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=days)
        
        logs = NutritionLog.query.filter(
            NutritionLog.user_id == user_id,
            NutritionLog.date >= start_date,
            NutritionLog.date <= end_date
        ).order_by(NutritionLog.date).all()
        
        if not logs:
            return jsonify({'message': 'No nutrition data available for the specified period'}), 404
        
        # Prepare data for charts
        dates = [log.date.isoformat() for log in logs]
        calories = [log.total_calories or 0 for log in logs]
        protein = [log.total_protein or 0 for log in logs]
        carbs = [log.total_carbs or 0 for log in logs]
        fat = [log.total_fat or 0 for log in logs]
        fiber = [log.total_fiber or 0 for log in logs]
        sugar = [log.total_sugar or 0 for log in logs]
        sodium = [log.total_sodium or 0 for log in logs]
        water = [log.water_intake or 0 for log in logs]
        
        # Calculate averages
        avg_calories = sum(calories) / len(calories) if calories else 0
        avg_protein = sum(protein) / len(protein) if protein else 0
        avg_carbs = sum(carbs) / len(carbs) if carbs else 0
        avg_fat = sum(fat) / len(fat) if fat else 0
        avg_fiber = sum(fiber) / len(fiber) if fiber else 0
        avg_sugar = sum(sugar) / len(sugar) if sugar else 0
        avg_sodium = sum(sodium) / len(sodium) if sodium else 0
        avg_water = sum(water) / len(water) if water else 0
        
        # Calculate macros percentage
        total_macros = avg_protein * 4 + avg_carbs * 4 + avg_fat * 9  # Calories from macros
        protein_percent = (avg_protein * 4 / total_macros * 100) if total_macros > 0 else 0
        carbs_percent = (avg_carbs * 4 / total_macros * 100) if total_macros > 0 else 0
        fat_percent = (avg_fat * 9 / total_macros * 100) if total_macros > 0 else 0
        
        # Calculate weekly averages
        weekly_data = {}
        for log in logs:
            week_start = log.date - timedelta(days=log.date.weekday())
            week_key = week_start.isoformat()
            
            if week_key not in weekly_data:
                weekly_data[week_key] = {
                    'calories': [],
                    'protein': [],
                    'carbs': [],
                    'fat': [],
                    'water': []
                }
            
            weekly_data[week_key]['calories'].append(log.total_calories or 0)
            weekly_data[week_key]['protein'].append(log.total_protein or 0)
            weekly_data[week_key]['carbs'].append(log.total_carbs or 0)
            weekly_data[week_key]['fat'].append(log.total_fat or 0)
            weekly_data[week_key]['water'].append(log.water_intake or 0)
        
        # Calculate weekly averages
        weekly_averages = {}
        for week_key, week_data in weekly_data.items():
            weekly_averages[week_key] = {
                'calories': sum(week_data['calories']) / len(week_data['calories']) if week_data['calories'] else 0,
                'protein': sum(week_data['protein']) / len(week_data['protein']) if week_data['protein'] else 0,
                'carbs': sum(week_data['carbs']) / len(week_data['carbs']) if week_data['carbs'] else 0,
                'fat': sum(week_data['fat']) / len(week_data['fat']) if week_data['fat'] else 0,
                'water': sum(week_data['water']) / len(week_data['water']) if week_data['water'] else 0
            }
        
        return jsonify({
            'dates': dates,
            'calories': calories,
            'protein': protein,
            'carbs': carbs,
            'fat': fat,
            'fiber': fiber,
            'sugar': sugar,
            'sodium': sodium,
            'water': water,
            'averages': {
                'calories': round(avg_calories, 2),
                'protein': round(avg_protein, 2),
                'carbs': round(avg_carbs, 2),
                'fat': round(avg_fat, 2),
                'fiber': round(avg_fiber, 2),
                'sugar': round(avg_sugar, 2),
                'sodium': round(avg_sodium, 2),
                'water': round(avg_water, 2)
            },
            'macros_percentage': {
                'protein': round(protein_percent, 2),
                'carbs': round(carbs_percent, 2),
                'fat': round(fat_percent, 2)
            },
            'weekly_averages': weekly_averages
        })
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error getting nutrition analytics: {str(e)}")
        return jsonify({'message': 'Failed to retrieve nutrition analytics'}), 500

# API Routes - Recommendations
@app.route('/api/recommendations', methods=['GET'])
@jwt_required()
def recommendations():
    """Get personalized recommendations"""
    user_id = int(int(get_jwt_identity()))
    user = User.query.get(user_id)
    
    if not user.profile:
        return jsonify({'message': 'Please complete your profile first'}), 400
    
    try:
        # Get user preferences
        diet_type = user.profile.diet_preferences or 'veg'
        health_goal = user.profile.health_goal or 'balanced'
        preferred_cuisines = json.loads(user.profile.preferred_cuisines) if user.profile.preferred_cuisines else []
        disliked_ingredients = json.loads(user.profile.disliked_ingredients) if user.profile.disliked_ingredients else []
        
        # Get recipes based on preferences
        recipes_query = Recipe.query.filter_by(is_approved=True)
        
        if diet_type != 'all':
            recipes_query = recipes_query.filter(Recipe.diet_type == diet_type)
        
        # Filter by preferred cuisines
        if preferred_cuisines:
            recipes_query = recipes_query.filter(Recipe.cuisine.in_(preferred_cuisines))
        
        # Filter by health goal if applicable
        if health_goal == 'weight_loss':
            recipes_query = recipes_query.filter(Recipe.cost < 150)  # Lower cost meals
        elif health_goal == 'muscle_gain':
            # High protein recipes
            recipes_query = recipes_query.filter(
                Recipe.nutrition_info.like('%"protein":%')
            )
        elif health_goal == 'heart_friendly':
            # Heart-friendly recipes
            recipes_query = recipes_query.filter(
                Recipe.health_tags.like('%heart_friendly%')
            )
        
        # Get top rated recipes
        recipes = recipes_query.order_by(desc(Recipe.rating)).limit(10).all()
        
        # Get products based on user's favorites and health score
        products_query = FoodProduct.query
        
        # If user has favorite products, get similar ones
        favorite_products = UserProduct.query.filter_by(
            user_id=user_id, 
            is_favorite=True
        ).all()
        
        if favorite_products:
            favorite_categories = set(up.product.category for up in favorite_products)
            products_query = products_query.filter(
                FoodProduct.category.in_(favorite_categories)
            )
        
        # Order by health score
        products = products_query.order_by(desc(FoodProduct.health_score)).limit(10).all()
        
        # Get user's blacklisted products to exclude
        blacklisted_product_ids = [
            up.product_id for up in UserProduct.query.filter_by(
                user_id=user_id, 
                is_blacklisted=True
            ).all()
        ]
        
        # Filter out blacklisted products
        products = [p for p in products if p.id not in blacklisted_product_ids]
        
        return jsonify({
            'recipes': [recipe.to_dict() for recipe in recipes],
            'products': [product.to_dict() for product in products]
        })
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error getting recommendations: {str(e)}")
        return jsonify({'message': 'Failed to retrieve recommendations'}), 500

# API Routes - Health Quotes
@app.route('/api/health-quotes', methods=['GET'])
def health_quotes():
    """Get health quotes"""
    try:
        quotes = get_random_health_quotes()
        if not quotes:
            quotes = [
                {'quote': 'A healthy outside starts from the inside.', 'author': 'Robert Urich'},
                {'quote': 'The first wealth is health.', 'author': 'Ralph Waldo Emerson'},
                {'quote': 'Take care of your body. It is the only place you have to live.', 'author': 'Jim Rohn'}
            ]
        return jsonify({'quotes': quotes})

    except SQLAlchemyError as e:
        app.logger.error(f"Database error getting health quotes: {str(e)}")
        return jsonify({
            'quotes': [
                {'quote': 'Let food be thy medicine and medicine be thy food.', 'author': 'Hippocrates'}
            ]
        })

# API Routes - Admin: Users
@app.route('/api/admin/users', methods=['GET'])
@jwt_required()
@admin_required
def admin_get_users():
    """Get all users (admin only)"""
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 20, type=int), 100)
    search = request.args.get('search', '')
    is_admin = request.args.get('is_admin')
    is_verified = request.args.get('is_verified')
    
    try:
        query = User.query
        
        # Apply filters
        if search:
            query = query.filter(or_(
                User.username.ilike(f'%{search}%'),
                User.email.ilike(f'%{search}%')
            ))
        
        if is_admin is not None:
            is_admin_bool = is_admin.lower() == 'true'
            query = query.filter_by(is_admin=is_admin_bool)
        
        if is_verified is not None:
            is_verified_bool = is_verified.lower() == 'true'
            query = query.filter_by(is_verified=is_verified_bool)
        
        # Paginate
        users = query.paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'users': [user.to_dict(include_sensitive=True) for user in users.items],
            'pagination': {
                'total': users.total,
                'pages': users.pages,
                'current_page': page,
                'per_page': per_page,
                'has_next': users.has_next,
                'has_prev': users.has_prev
            }
        })
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error getting admin users: {str(e)}")
        return jsonify({'message': 'Failed to retrieve users'}), 500

@app.route('/api/admin/users/<int:user_id>', methods=['GET', 'PUT', 'DELETE'])
@jwt_required()
@admin_required
def admin_manage_user(user_id):
    """Get, update, or delete user (admin only)"""
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'message': 'User not found'}), 404
    
    if request.method == 'GET':
        return jsonify(user.to_dict(include_sensitive=True))
    
    elif request.method == 'PUT':
        data = request.get_json()
        
        try:
            # Update user fields
            if 'username' in data:
                # Check if username is already taken by another user
                existing_user = User.query.filter_by(username=data['username']).first()
                if existing_user and existing_user.id != user_id:
                    return jsonify({'message': 'Username already exists'}), 409
                user.username = data['username']
            
            if 'email' in data:
                # Check if email is already taken by another user
                existing_user = User.query.filter_by(email=data['email']).first()
                if existing_user and existing_user.id != user_id:
                    return jsonify({'message': 'Email already exists'}), 409
                user.email = data['email']
            
            if 'is_admin' in data:
                user.is_admin = data['is_admin']
            
            if 'is_verified' in data:
                user.is_verified = data['is_verified']
            
            if 'password' in data and data['password']:
                user.set_password(data['password'])
            
            user.updated_at = datetime.utcnow()
            db.session.commit()
            
            return jsonify({
                'message': 'User updated successfully',
                'user': user.to_dict(include_sensitive=True)
            })
        
        except SQLAlchemyError as e:
            db.session.rollback()
            app.logger.error(f"Database error updating user: {str(e)}")
            return jsonify({'message': 'Failed to update user'}), 500
    
    elif request.method == 'DELETE':
        try:
            db.session.delete(user)
            db.session.commit()
            
            return jsonify({'message': 'User deleted successfully'})
        
        except SQLAlchemyError as e:
            db.session.rollback()
            app.logger.error(f"Database error deleting user: {str(e)}")
            return jsonify({'message': 'Failed to delete user'}), 500

# API Routes - Admin: Recipes
@app.route('/api/admin/recipes', methods=['GET', 'POST'])
@jwt_required()
@admin_required
def admin_manage_recipes():
    """Get or create recipes (admin only)"""
    if request.method == 'GET':
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('per_page', 20, type=int), 100)
        search = request.args.get('search', '')
        cuisine = request.args.get('cuisine', '')
        meal_type = request.args.get('meal_type', '')
        diet_type = request.args.get('diet_type', '')
        is_approved = request.args.get('is_approved')
        is_manual = request.args.get('is_manual')
        sort_by = request.args.get('sort_by', 'name')
        sort_order = request.args.get('sort_order', 'asc')
        
        try:
            query = Recipe.query
            
            # Apply filters
            if search:
                query = query.filter(or_(
                    Recipe.name.ilike(f'%{search}%'),
                    Recipe.cuisine.ilike(f'%{search}%'),
                    Recipe.meal_type.ilike(f'%{search}%')
                ))
            
            if cuisine:
                query = query.filter(Recipe.cuisine == cuisine)
            
            if meal_type:
                query = query.filter(Recipe.meal_type == meal_type)
            
            if diet_type:
                query = query.filter(Recipe.diet_type == diet_type)
            
            if is_approved is not None:
                is_approved_bool = is_approved.lower() == 'true'
                query = query.filter(Recipe.is_approved == is_approved_bool)
            
            if is_manual is not None:
                is_manual_bool = is_manual.lower() == 'true'
                query = query.filter(Recipe.is_manual == is_manual_bool)
            
            # Apply sorting
            if sort_by == 'name':
                if sort_order == 'desc':
                    query = query.order_by(desc(Recipe.name))
                else:
                    query = query.order_by(asc(Recipe.name))
            elif sort_by == 'rating':
                if sort_order == 'desc':
                    query = query.order_by(desc(Recipe.rating))
                else:
                    query = query.order_by(asc(Recipe.rating))
            elif sort_by == 'created_at':
                if sort_order == 'desc':
                    query = query.order_by(desc(Recipe.created_at))
                else:
                    query = query.order_by(asc(Recipe.created_at))
            
            # Paginate
            recipes = query.paginate(page=page, per_page=per_page, error_out=False)
            
            return jsonify({
                'recipes': [recipe.to_dict() for recipe in recipes.items],
                'pagination': {
                    'total': recipes.total,
                    'pages': recipes.pages,
                    'current_page': page,
                    'per_page': per_page,
                    'has_next': recipes.has_next,
                    'has_prev': recipes.has_prev
                }
            })
        
        except SQLAlchemyError as e:
            app.logger.error(f"Database error getting admin recipes: {str(e)}")
            return jsonify({'message': 'Failed to retrieve recipes'}), 500
    
    # POST method - add new recipe
    data = request.get_json()
    
    # Validate required fields
    if not data.get('name') or not data.get('ingredients'):
        return jsonify({'message': 'Name and ingredients are required'}), 400
    
    try:
        recipe = Recipe(
            name=data['name'],
            description=data.get('description', ''),
            instructions=json.dumps(data.get('instructions', [])),
            prep_time=int(data.get('prep_time', 0)),
            cook_time=int(data.get('cook_time', 0)),
            servings=int(data.get('servings', 1)),
            difficulty=data.get('difficulty', 'medium'),
            cuisine=data.get('cuisine', 'Indian'),
            meal_type=data.get('meal_type', 'lunch'),
            diet_type=data.get('diet_type', 'veg'),
            nutrition_info=json.dumps(data.get('nutrition_info', {})),
            ingredients=json.dumps(data['ingredients']),
            cost=float(data.get('cost', 0)),
            health_tags=json.dumps(data.get('health_tags', [])),
            image_url=data.get('image_url', ''),
            is_approved=data.get('is_approved', True),
            is_manual=data.get('is_manual', True),
            created_by=int(get_jwt_identity())
        )
        
        db.session.add(recipe)
        db.session.commit()
        
        return jsonify({
            'message': 'Recipe added successfully',
            'recipe': recipe.to_dict()
        }), 201
    
    except (ValueError, json.JSONDecodeError, SQLAlchemyError) as e:
        db.session.rollback()
        app.logger.error(f"Error adding recipe: {str(e)}")
        return jsonify({'message': 'Failed to add recipe'}), 500

@app.route('/api/admin/recipes/<int:recipe_id>', methods=['GET', 'PUT', 'DELETE'])
@jwt_required()
@admin_required
def admin_manage_recipe(recipe_id):
    """Get, update, or delete recipe (admin only)"""
    recipe = Recipe.query.get(recipe_id)
    
    if not recipe:
        return jsonify({'message': 'Recipe not found'}), 404
    
    if request.method == 'GET':
        return jsonify(recipe.to_dict())
    
    elif request.method == 'PUT':
        data = request.get_json()
        
        try:
            # Update recipe fields
            if 'name' in data:
                recipe.name = data['name']
            if 'description' in data:
                recipe.description = data['description']
            if 'instructions' in data:
                recipe.instructions = json.dumps(data['instructions'])
            if 'prep_time' in data:
                recipe.prep_time = int(data['prep_time'])
            if 'cook_time' in data:
                recipe.cook_time = int(data['cook_time'])
            if 'servings' in data:
                recipe.servings = int(data['servings'])
            if 'difficulty' in data:
                recipe.difficulty = data['difficulty']
            if 'cuisine' in data:
                recipe.cuisine = data['cuisine']
            if 'meal_type' in data:
                recipe.meal_type = data['meal_type']
            if 'diet_type' in data:
                recipe.diet_type = data['diet_type']
            if 'nutrition_info' in data:
                recipe.nutrition_info = json.dumps(data['nutrition_info'])
            if 'ingredients' in data:
                recipe.ingredients = json.dumps(data['ingredients'])
            if 'cost' in data:
                recipe.cost = float(data['cost'])
            if 'health_tags' in data:
                recipe.health_tags = json.dumps(data['health_tags'])
            if 'image_url' in data:
                recipe.image_url = data['image_url']
            if 'is_approved' in data:
                recipe.is_approved = data['is_approved']
            
            recipe.updated_at = datetime.utcnow()
            db.session.commit()
            
            return jsonify({
                'message': 'Recipe updated successfully',
                'recipe': recipe.to_dict()
            })
        
        except (ValueError, json.JSONDecodeError, SQLAlchemyError) as e:
            db.session.rollback()
            app.logger.error(f"Error updating recipe: {str(e)}")
            return jsonify({'message': 'Failed to update recipe'}), 500
    
    elif request.method == 'DELETE':
        try:
            db.session.delete(recipe)
            db.session.commit()
            
            return jsonify({'message': 'Recipe deleted successfully'})
        
        except SQLAlchemyError as e:
            db.session.rollback()
            app.logger.error(f"Error deleting recipe: {str(e)}")
            return jsonify({'message': 'Failed to delete recipe'}), 500

# API Routes - Admin: Products
@app.route('/api/admin/products', methods=['GET'])
@jwt_required()
@admin_required
def admin_get_products():
    """Get all products (admin only)"""
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 20, type=int), 100)
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    data_source = request.args.get('data_source', '')
    min_health_score = request.args.get('min_health_score', 0, type=int)
    max_health_score = request.args.get('max_health_score', 100, type=int)
    sort_by = request.args.get('sort_by', 'name')
    sort_order = request.args.get('sort_order', 'asc')
    
    try:
        query = FoodProduct.query
        
        # Apply filters
        if search:
            query = query.filter(or_(
                FoodProduct.name.ilike(f'%{search}%'),
                FoodProduct.brand.ilike(f'%{search}%'),
                FoodProduct.category.ilike(f'%{search}%'),
                FoodProduct.barcode.ilike(f'%{search}%')
            ))
        
        if category:
            query = query.filter(FoodProduct.category == category)
        
        if data_source:
            query = query.filter(FoodProduct.data_source == data_source)
        
        query = query.filter(
            FoodProduct.health_score >= min_health_score,
            FoodProduct.health_score <= max_health_score
        )
        
        # Apply sorting
        if sort_by == 'name':
            if sort_order == 'desc':
                query = query.order_by(desc(FoodProduct.name))
            else:
                query = query.order_by(asc(FoodProduct.name))
        elif sort_by == 'health_score':
            if sort_order == 'desc':
                query = query.order_by(desc(FoodProduct.health_score))
            else:
                query = query.order_by(asc(FoodProduct.health_score))
        elif sort_by == 'price':
            if sort_order == 'desc':
                query = query.order_by(desc(FoodProduct.price))
            else:
                query = query.order_by(asc(FoodProduct.price))
        elif sort_by == 'created_at':
            if sort_order == 'desc':
                query = query.order_by(desc(FoodProduct.created_at))
            else:
                query = query.order_by(asc(FoodProduct.created_at))
        
        # Paginate
        products = query.paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'products': [product.to_dict() for product in products.items],
            'pagination': {
                'total': products.total,
                'pages': products.pages,
                'current_page': page,
                'per_page': per_page,
                'has_next': products.has_next,
                'has_prev': products.has_prev
            }
        })
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error getting admin products: {str(e)}")
        return jsonify({'message': 'Failed to retrieve products'}), 500

@app.route('/api/admin/products', methods=['POST'])
@jwt_required()
@admin_required
def admin_add_product():
    """Add new product (admin only)"""
    data = request.get_json()
    
    # Validate required fields
    if not data.get('barcode') or not data.get('name'):
        return jsonify({'message': 'Barcode and name are required'}), 400
    
    try:
        normalized_barcode = normalize_barcode(data.get('barcode'))
        if not normalized_barcode:
            return jsonify({'message': 'Barcode is required'}), 400

        # Check if product with this barcode already exists
        existing_product, _ = find_product_by_barcode(normalized_barcode)
        if existing_product and existing_product.data_source in ADMIN_PRODUCT_SOURCES:
            return jsonify({'message': 'Product with this barcode already exists'}), 409
        existing_by_name_brand = FoodProduct.query.filter(
            FoodProduct.id != (existing_product.id if existing_product else 0),
            func.lower(FoodProduct.name) == str(data.get('name', '')).strip().lower(),
            func.lower(FoodProduct.brand) == str(data.get('brand', '')).strip().lower()
        ).first()
        if existing_by_name_brand:
            return jsonify({'message': 'A product with the same name and brand already exists'}), 409

        # Process ingredients with health colors
        ingredients_value = data.get('ingredients', [])
        if isinstance(ingredients_value, list):
            ingredients_value = json.dumps(ingredients_value)
        elif isinstance(ingredients_value, str):
            try:
                # Try to parse as JSON first
                json.loads(ingredients_value)
            except json.JSONDecodeError:
                # If not JSON, treat as plain text and normalize
                ingredients_value = normalize_ingredients_data(ingredients_value)
        
        # Process nutrition info
        nutrition_info_value = data.get('nutrition_info', {})
        if isinstance(nutrition_info_value, str):
            try:
                nutrition_info_value = json.loads(nutrition_info_value)
            except json.JSONDecodeError:
                nutrition_info_value = {}
        elif nutrition_info_value is None:
            nutrition_info_value = {}
        
        # Process tags
        tags_value = data.get('tags', [])
        if isinstance(tags_value, list):
            tags_value = json.dumps(tags_value)
        
        # Process healthier alternatives
        alternatives_value = data.get('healthier_alternatives', [])
        if isinstance(alternatives_value, list):
            alternatives_value = json.dumps(alternatives_value)
        
        # Process allergy info
        allergy_value = data.get('allergy_info', [])
        if isinstance(allergy_value, list):
            allergy_value = json.dumps(allergy_value)
        
        # Calculate price per unit if quantity and price provided
        price_per_unit = None
        if data.get('price') and data.get('quantity'):
            try:
                price = float(data.get('price', 0))
                quantity_str = data.get('quantity', '').strip()
                # Simple price per unit calculation (can be enhanced)
                if quantity_str:
                    price_per_unit = price  # For now, just store the price
            except (ValueError, TypeError):
                pass
        
        normalized_ingredients_list = []
        try:
            parsed_ingredients = json.loads(ingredients_value) if ingredients_value else []
            if isinstance(parsed_ingredients, list):
                normalized_ingredients_list = parsed_ingredients
        except Exception:
            normalized_ingredients_list = []

        requested_health_score = data.get('health_score')
        computed_health_score = compute_product_health_score(nutrition_info_value, normalized_ingredients_list)

        target_product = existing_product if existing_product else FoodProduct()
        target_product.barcode = normalized_barcode
        target_product.fdc_id = data.get('fdc_id')
        target_product.name = data['name']
        target_product.brand = data.get('brand', '')
        target_product.description = data.get('description', '')
        target_product.category = data.get('category', '')
        target_product.tags = tags_value
        target_product.ingredients = ingredients_value
        target_product.nutrition_info = json.dumps(nutrition_info_value)
        target_product.health_score = int(requested_health_score) if requested_health_score is not None else computed_health_score
        target_product.processed_level = int(data.get('processed_level', 3))
        target_product.price = float(data.get('price', 0))
        target_product.quantity = data.get('quantity', '')
        target_product.price_per_unit = price_per_unit
        target_product.image_url = data.get('image_url', '')
        target_product.serving_size = data.get('serving_size', '100g')
        target_product.serving_size_unit = data.get('serving_size_unit', 'g')
        target_product.upc = data.get('upc')
        target_product.data_source = 'manual'
        target_product.healthier_alternatives = alternatives_value
        target_product.allergy_info = allergy_value
        target_product.shelf_life = data.get('shelf_life', '')
        target_product.storage_instructions = data.get('storage_instructions', '')
        target_product.country_of_origin = data.get('country_of_origin', '')
        target_product.last_updated = datetime.utcnow()
        target_product.updated_at = datetime.utcnow()

        if not existing_product:
            db.session.add(target_product)
        db.session.commit()
        
        return jsonify({
            'message': 'Product saved to admin catalog successfully',
            'product': target_product.to_dict()
        }), 201
    
    except (ValueError, json.JSONDecodeError, SQLAlchemyError) as e:
        db.session.rollback()
        app.logger.error(f"Error adding product: {str(e)}")
        return jsonify({'message': 'Failed to add product'}), 500

@app.route('/api/admin/products/<int:product_id>', methods=['GET', 'PUT', 'DELETE'])
@jwt_required()
@admin_required
def admin_manage_product(product_id):
    """Get, update, or delete product (admin only)"""
    product = FoodProduct.query.get(product_id)
    
    if not product:
        return jsonify({'message': 'Product not found'}), 404
    
    if request.method == 'GET':
        return jsonify(product.to_dict())
    
    elif request.method == 'PUT':
        data = request.get_json()
        
        try:
            if 'name' in data or 'brand' in data:
                requested_name = str(data.get('name', product.name)).strip().lower()
                requested_brand = str(data.get('brand', product.brand or '')).strip().lower()
                duplicate_product = FoodProduct.query.filter(
                    FoodProduct.id != product.id,
                    func.lower(FoodProduct.name) == requested_name,
                    func.lower(FoodProduct.brand) == requested_brand
                ).first()
                if duplicate_product:
                    return jsonify({'message': 'A product with the same name and brand already exists'}), 409
            if 'barcode' in data:
                normalized_barcode = normalize_barcode(data.get('barcode'))
                if not normalized_barcode:
                    return jsonify({'message': 'Barcode is required'}), 400
                duplicate_barcode, _ = find_product_by_barcode(normalized_barcode)
                if duplicate_barcode and duplicate_barcode.id != product.id:
                    return jsonify({'message': 'Product with this barcode already exists'}), 409
                product.barcode = normalized_barcode
            # Update product fields
            if 'name' in data:
                product.name = data['name']
            if 'brand' in data:
                product.brand = data['brand']
            if 'description' in data:
                product.description = data['description']
            if 'category' in data:
                product.category = data['category']
            if 'tags' in data:
                tags_value = data['tags']
                if isinstance(tags_value, list):
                    product.tags = json.dumps(tags_value)
            if 'ingredients' in data:
                ingredients_value = data['ingredients']
                if isinstance(ingredients_value, list):
                    product.ingredients = json.dumps(ingredients_value)
                elif isinstance(ingredients_value, str):
                    try:
                        json.loads(ingredients_value)
                        product.ingredients = ingredients_value
                    except json.JSONDecodeError:
                        product.ingredients = normalize_ingredients_data(ingredients_value)
            if 'nutrition_info' in data:
                nutrition_info_value = data['nutrition_info']
                if isinstance(nutrition_info_value, str):
                    try:
                        nutrition_info_value = json.loads(nutrition_info_value)
                    except json.JSONDecodeError:
                        nutrition_info_value = {}
                elif nutrition_info_value is None:
                    nutrition_info_value = {}
                product.nutrition_info = json.dumps(nutrition_info_value)
            if 'health_score' in data:
                product.health_score = int(data['health_score'])
            if 'processed_level' in data:
                product.processed_level = int(data['processed_level'])
            if 'price' in data:
                product.price = float(data['price'])
            if 'quantity' in data:
                product.quantity = data['quantity']
            if 'price_per_unit' in data:
                product.price_per_unit = float(data['price_per_unit']) if data['price_per_unit'] else None
            if 'image_url' in data:
                product.image_url = data['image_url']
            if 'serving_size' in data:
                product.serving_size = data['serving_size']
            if 'serving_size_unit' in data:
                product.serving_size_unit = data['serving_size_unit']
            if 'upc' in data:
                product.upc = data['upc']
            if 'healthier_alternatives' in data:
                alternatives_value = data['healthier_alternatives']
                if isinstance(alternatives_value, list):
                    product.healthier_alternatives = json.dumps(alternatives_value)
            if 'allergy_info' in data:
                allergy_value = data['allergy_info']
                if isinstance(allergy_value, list):
                    product.allergy_info = json.dumps(allergy_value)
            if 'shelf_life' in data:
                product.shelf_life = data['shelf_life']
            if 'storage_instructions' in data:
                product.storage_instructions = data['storage_instructions']
            if 'country_of_origin' in data:
                product.country_of_origin = data['country_of_origin']

            # Auto-compute health score when nutrition/ingredients change and explicit score is not supplied
            if 'health_score' not in data and ('nutrition_info' in data or 'ingredients' in data):
                try:
                    ni = json.loads(product.nutrition_info) if product.nutrition_info else {}
                except Exception:
                    ni = {}
                try:
                    ing = json.loads(product.ingredients) if product.ingredients else []
                except Exception:
                    ing = []
                product.health_score = compute_product_health_score(ni, ing)
            
            product.last_updated = datetime.utcnow()
            product.updated_at = datetime.utcnow()
            db.session.commit()
            
            return jsonify({
                'message': 'Product updated successfully',
                'product': product.to_dict()
            })
        
        except (ValueError, json.JSONDecodeError, SQLAlchemyError) as e:
            db.session.rollback()
            app.logger.error(f"Error updating product: {str(e)}")
            return jsonify({'message': 'Failed to update product'}), 500
    
    elif request.method == 'DELETE':
        try:
            # Cleanup dependent records to avoid FK constraint failures
            InventoryItem.query.filter_by(product_id=product.id).delete(synchronize_session=False)
            UserProduct.query.filter_by(product_id=product.id).delete(synchronize_session=False)
            BarcodeScan.query.filter_by(product_id=product.id).delete(synchronize_session=False)

            db.session.delete(product)
            db.session.commit()
            
            return jsonify({'message': 'Product deleted successfully'})
        
        except SQLAlchemyError as e:
            db.session.rollback()
            app.logger.error(f"Error deleting product: {str(e)}")
            return jsonify({'message': 'Failed to delete product'}), 500

@app.route('/api/admin/products/bulk-import', methods=['POST'])
@jwt_required()
@admin_required
def admin_bulk_import_products():
    """Bulk import products from CSV (admin only)"""
    if 'file' not in request.files:
        return jsonify({'message': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'message': 'No file selected'}), 400
    
    if not file.filename.endswith('.csv'):
        return jsonify({'message': 'File must be a CSV'}), 400
    
    try:
        # Read CSV file
        stream = io.StringIO(file.stream.read().decode("utf8"), newline=None)
        csv_reader = csv.DictReader(stream)
        
        imported_count = 0
        skipped_count = 0
        errors = []
        
        for row_num, row in enumerate(csv_reader, 1):
            try:
                # Validate required fields
                if not row.get('barcode') or not row.get('name'):
                    errors.append(f"Row {row_num}: Missing barcode or name")
                    skipped_count += 1
                    continue
                
                # Check if product already exists
                normalized_barcode = normalize_barcode(row.get('barcode'))
                if not normalized_barcode:
                    errors.append(f"Row {row_num}: Invalid barcode")
                    skipped_count += 1
                    continue

                existing_product, _ = find_product_by_barcode(normalized_barcode)
                if existing_product:
                    errors.append(f"Row {row_num}: Product with barcode {row['barcode']} already exists")
                    skipped_count += 1
                    continue
                
                # Parse nutrition info
                nutrition_info = {}
                if row.get('calories'):
                    nutrition_info['calories'] = float(row['calories'])
                if row.get('protein'):
                    nutrition_info['protein'] = float(row['protein'])
                if row.get('carbs'):
                    nutrition_info['carbs'] = float(row['carbs'])
                if row.get('fat'):
                    nutrition_info['fat'] = float(row['fat'])
                if row.get('fiber'):
                    nutrition_info['fiber'] = float(row['fiber'])
                if row.get('sodium'):
                    nutrition_info['sodium'] = float(row['sodium'])
                
                # Create product
                product = FoodProduct(
                    barcode=normalized_barcode,
                    name=row['name'],
                    brand=row.get('brand', ''),
                    category=row.get('category', ''),
                    ingredients=row.get('ingredients', ''),
                    nutrition_info=json.dumps(nutrition_info),
                    health_score=int(row.get('health_score', 50)),
                    processed_level=int(row.get('processed_level', 3)),
                    price=float(row.get('price', 0)),
                    image_url=row.get('image_url', ''),
                    serving_size=row.get('serving_size', '100g'),
                    serving_size_unit=row.get('serving_size_unit', 'g'),
                    upc=row.get('upc'),
                    data_source='bulk_import'
                )
                
                db.session.add(product)
                imported_count += 1
                
            except (ValueError, KeyError) as e:
                errors.append(f"Row {row_num}: {str(e)}")
                skipped_count += 1
                continue
        
        # Commit all products
        db.session.commit()
        
        return jsonify({
            'message': 'Bulk import completed',
            'imported_count': imported_count,
            'skipped_count': skipped_count,
            'errors': errors
        })
    
    except Exception as e:
        db.session.rollback()
        app.logger.error(f"Error during bulk import: {str(e)}")
        return jsonify({'message': f'Bulk import failed: {str(e)}'}), 500

# API Routes - Admin: City Prices
@app.route('/api/admin/city-prices', methods=['GET', 'POST'])
@jwt_required()
@admin_required
def admin_manage_city_prices():
    """Get or create city price multipliers (admin only)"""
    if request.method == 'GET':
        try:
            prices = CityPriceMultiplier.query.order_by(
                CityPriceMultiplier.state, 
                CityPriceMultiplier.city
            ).all()
            
            return jsonify({
                'city_prices': [price.to_dict() for price in prices]
            })
        
        except SQLAlchemyError as e:
            app.logger.error(f"Database error getting city prices: {str(e)}")
            return jsonify({'message': 'Failed to retrieve city prices'}), 500
    
    # POST method - add new city price multiplier
    data = request.get_json()
    
    if not data.get('state') or not data.get('city'):
        return jsonify({'message': 'State and city are required'}), 400
    
    try:
        # Check if already exists
        existing = CityPriceMultiplier.query.filter_by(
            state=data['state'],
            city=data['city']
        ).first()
        
        if existing:
            # Update existing
            existing.multiplier = float(data.get('multiplier', 1.0))
            existing.updated_at = datetime.utcnow()
            city_price = existing
        else:
            # Create new
            city_price = CityPriceMultiplier(
                state=data['state'],
                city=data['city'],
                multiplier=float(data.get('multiplier', 1.0))
            )
            db.session.add(city_price)
        
        db.session.commit()
        
        return jsonify({
            'message': 'City price multiplier saved successfully',
            'city_price': city_price.to_dict()
        }), 201
    
    except (ValueError, SQLAlchemyError) as e:
        db.session.rollback()
        app.logger.error(f"Error saving city price: {str(e)}")
        return jsonify({'message': 'Failed to save city price multiplier'}), 500

@app.route('/api/admin/city-prices/<int:price_id>', methods=['PUT', 'DELETE'])
@jwt_required()
@admin_required
def admin_manage_city_price(price_id):
    """Update or delete city price multiplier (admin only)"""
    city_price = CityPriceMultiplier.query.get(price_id)
    
    if not city_price:
        return jsonify({'message': 'City price multiplier not found'}), 404
    
    if request.method == 'PUT':
        data = request.get_json()
        
        try:
            if 'state' in data:
                city_price.state = data['state']
            if 'city' in data:
                city_price.city = data['city']
            if 'multiplier' in data:
                city_price.multiplier = float(data['multiplier'])
            
            city_price.updated_at = datetime.utcnow()
            db.session.commit()
            
            return jsonify({
                'message': 'City price multiplier updated successfully',
                'city_price': city_price.to_dict()
            })
        
        except (ValueError, SQLAlchemyError) as e:
            db.session.rollback()
            app.logger.error(f"Error updating city price: {str(e)}")
            return jsonify({'message': 'Failed to update city price multiplier'}), 500
    
    elif request.method == 'DELETE':
        try:
            db.session.delete(city_price)
            db.session.commit()
            
            return jsonify({'message': 'City price multiplier deleted successfully'})
        
        except SQLAlchemyError as e:
            db.session.rollback()
            app.logger.error(f"Error deleting city price: {str(e)}")
            return jsonify({'message': 'Failed to delete city price multiplier'}), 500

# API Routes - Admin: Health Quotes
@app.route('/api/admin/health-quotes', methods=['GET', 'POST'])
@jwt_required()
@admin_required
def admin_manage_health_quotes():
    """Get or create health quotes (admin only)"""
    if request.method == 'GET':
        try:
            quotes = HealthQuote.query.order_by(desc(HealthQuote.created_at)).all()
            
            return jsonify({
                'health_quotes': [quote.to_dict() for quote in quotes]
            })
        
        except SQLAlchemyError as e:
            app.logger.error(f"Database error getting health quotes: {str(e)}")
            return jsonify({'message': 'Failed to retrieve health quotes'}), 500
    
    # POST method - add new health quote
    data = request.get_json()
    
    if not data.get('quote'):
        return jsonify({'message': 'Quote text is required'}), 400
    
    try:
        quote = HealthQuote(
            quote=data['quote'],
            author=data.get('author', ''),
            is_active=data.get('is_active', True)
        )
        
        db.session.add(quote)
        db.session.commit()
        
        return jsonify({
            'message': 'Health quote added successfully',
            'health_quote': quote.to_dict()
        }), 201
    
    except SQLAlchemyError as e:
        db.session.rollback()
        app.logger.error(f"Error adding health quote: {str(e)}")
        return jsonify({'message': 'Failed to add health quote'}), 500

@app.route('/api/admin/health-quotes/<int:quote_id>', methods=['PUT', 'DELETE'])
@jwt_required()
@admin_required
def admin_manage_health_quote(quote_id):
    """Update or delete health quote (admin only)"""
    quote = HealthQuote.query.get(quote_id)
    
    if not quote:
        return jsonify({'message': 'Health quote not found'}), 404
    
    if request.method == 'PUT':
        data = request.get_json()
        
        try:
            if 'quote' in data:
                quote.quote = data['quote']
            if 'author' in data:
                quote.author = data['author']
            if 'is_active' in data:
                quote.is_active = data['is_active']
            
            db.session.commit()
            
            return jsonify({
                'message': 'Health quote updated successfully',
                'health_quote': quote.to_dict()
            })
        
        except SQLAlchemyError as e:
            db.session.rollback()
            app.logger.error(f"Error updating health quote: {str(e)}")
            return jsonify({'message': 'Failed to update health quote'}), 500
    
    elif request.method == 'DELETE':
        try:
            db.session.delete(quote)
            db.session.commit()
            
            return jsonify({'message': 'Health quote deleted successfully'})
        
        except SQLAlchemyError as e:
            db.session.rollback()
            app.logger.error(f"Error deleting health quote: {str(e)}")
            return jsonify({'message': 'Failed to delete health quote'}), 500

# API Routes - Admin: Analytics
@app.route('/api/admin/analytics', methods=['GET'])
@jwt_required()
@admin_required
def admin_analytics():
    """Get system analytics (admin only)"""
    try:
        # Get user statistics
        total_users = User.query.count()
        verified_users = User.query.filter_by(is_verified=True).count()
        admin_users = User.query.filter_by(is_admin=True).count()
        active_users = User.query.filter(
            User.last_login >= datetime.utcnow() - timedelta(days=30)
        ).count()
        
        # Get recipe statistics
        total_recipes = Recipe.query.count()
        approved_recipes = Recipe.query.filter_by(is_approved=True).count()
        pending_recipes = Recipe.query.filter_by(is_approved=False).count()
        manual_recipes = Recipe.query.filter_by(is_manual=True).count()
        veg_recipes = Recipe.query.filter_by(diet_type='veg').count()
        non_veg_recipes = Recipe.query.filter_by(diet_type='non_veg').count()
        eggetarian_recipes = Recipe.query.filter_by(diet_type='eggetarian').count()
        heart_friendly_recipes = Recipe.query.filter(
            Recipe.health_tags.like('%heart_friendly%')
        ).count()
        
        # Get product statistics
        total_products = FoodProduct.query.count()
        avg_health_score = db.session.query(func.avg(FoodProduct.health_score)).scalar() or 0
        usda_products = FoodProduct.query.filter_by(data_source='usda').count()
        manual_products = FoodProduct.query.filter_by(data_source='manual').count()
        
        # Get meal plan statistics
        total_meal_plans = MealPlan.query.count()
        active_meal_plans = MealPlan.query.filter_by(is_active=True).count()
        
        # Get shopping list statistics
        total_shopping_lists = ShoppingList.query.count()
        ordered_lists = ShoppingList.query.filter_by(is_ordered=True).count()
        completed_lists = ShoppingList.query.filter_by(is_completed=True).count()
        
        # Get nutrition log statistics
        total_nutrition_logs = NutritionLog.query.count()
        logs_last_30_days = NutritionLog.query.filter(
            NutritionLog.date >= datetime.now().date() - timedelta(days=30)
        ).count()
        
        # Get user product statistics
        total_user_products = UserProduct.query.count()
        favorite_products = UserProduct.query.filter_by(is_favorite=True).count()
        blacklisted_products = UserProduct.query.filter_by(is_blacklisted=True).count()
        
        # Get top categories
        top_categories = db.session.query(
            FoodProduct.category,
            func.count(FoodProduct.id).label('count')
        ).group_by(FoodProduct.category).order_by(desc('count')).limit(10).all()
        
        # Get top cuisines
        top_cuisines = db.session.query(
            Recipe.cuisine,
            func.count(Recipe.id).label('count')
        ).group_by(Recipe.cuisine).order_by(desc('count')).limit(10).all()
        
        return jsonify({
            'users': {
                'total': total_users,
                'verified': verified_users,
                'admin': admin_users,
                'active': active_users
            },
            'recipes': {
                'total': total_recipes,
                'approved': approved_recipes,
                'pending': pending_recipes,
                'veg': veg_recipes,
                'non_veg': non_veg_recipes,
                'eggetarian': eggetarian_recipes,
                'heart_friendly': heart_friendly_recipes
            },
            'products': {
                'total': total_products,
                'avg_health_score': round(avg_health_score, 2),
                'usda': usda_products,
                'manual': manual_products
            },
            'meal_plans': {
                'total': total_meal_plans,
                'active': active_meal_plans
            },
            'shopping_lists': {
                'total': total_shopping_lists,
                'ordered': ordered_lists,
                'completed': completed_lists
            },
            'nutrition_logs': {
                'total': total_nutrition_logs,
                'last_30_days': logs_last_30_days
            },
            'user_products': {
                'total': total_user_products,
                'favorites': favorite_products,
                'blacklisted': blacklisted_products
            },
            'top_categories': [
                {'category': cat, 'count': count} for cat, count in top_categories
            ],
            'top_cuisines': [
                {'cuisine': cuisine, 'count': count} for cuisine, count in top_cuisines
            ]
        })
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error getting admin analytics: {str(e)}")
        return jsonify({'message': 'Failed to retrieve analytics'}), 500

# API Routes - Admin: System Settings
@app.route('/api/admin/settings', methods=['GET', 'PUT'])
@jwt_required()
@admin_required
def admin_system_settings():
    """Get or update system settings (admin only)"""
    if request.method == 'GET':
        try:
            settings = SystemSettings.query.all()
            
            return jsonify({
                'settings': {
                    setting.key: setting.value for setting in settings
                }
            })
        
        except SQLAlchemyError as e:
            app.logger.error(f"Database error getting system settings: {str(e)}")
            return jsonify({'message': 'Failed to retrieve system settings'}), 500
    
    # PUT method - update system settings
    data = request.get_json()
    
    if not data:
        return jsonify({'message': 'No settings provided'}), 400
    
    try:
        for key, value in data.items():
            set_system_setting(key, str(value))
        
        return jsonify({'message': 'System settings updated successfully'})
    
    except SQLAlchemyError as e:
        db.session.rollback()
        app.logger.error(f"Error updating system settings: {str(e)}")
        return jsonify({'message': 'Failed to update system settings'}), 500

# API Routes - Admin: Export Data
@app.route('/api/admin/export/<data_type>', methods=['GET'])
@jwt_required()
@admin_required
def admin_export_data(data_type):
    """Export system data (admin only)"""
    if data_type not in ['users', 'recipes', 'products', 'meal_plans', 'nutrition_logs']:
        return jsonify({'message': 'Invalid data type'}), 400
    
    try:
        # Get data based on type
        if data_type == 'users':
            data = User.query.all()
            filename = 'users_export.csv'
            headers = ['id', 'username', 'email', 'is_admin', 'is_verified', 'created_at']
            rows = []
            for item in data:
                rows.append([
                    item.id,
                    item.username,
                    item.email,
                    item.is_admin,
                    item.is_verified,
                    item.created_at.isoformat()
                ])
        
        elif data_type == 'recipes':
            data = Recipe.query.all()
            filename = 'recipes_export.csv'
            headers = ['id', 'name', 'cuisine', 'meal_type', 'diet_type', 'cost', 'rating', 'created_at', 'is_manual']
            rows = []
            for item in data:
                rows.append([
                    item.id,
                    item.name,
                    item.cuisine,
                    item.meal_type,
                    item.diet_type,
                    item.cost,
                    item.rating,
                    item.created_at.isoformat(),
                    item.is_manual
                ])
        
        elif data_type == 'products':
            data = FoodProduct.query.all()
            filename = 'products_export.csv'
            headers = ['id', 'barcode', 'name', 'brand', 'category', 'health_score', 'price', 'data_source']
            rows = []
            for item in data:
                rows.append([
                    item.id,
                    item.barcode,
                    item.name,
                    item.brand,
                    item.category,
                    item.health_score,
                    item.price,
                    item.data_source
                ])
        
        elif data_type == 'meal_plans':
            data = MealPlan.query.all()
            filename = 'meal_plans_export.csv'
            headers = ['id', 'user_id', 'name', 'start_date', 'end_date', 'total_cost', 'total_calories', 'created_at']
            rows = []
            for item in data:
                rows.append([
                    item.id,
                    item.user_id,
                    item.name,
                    item.start_date.isoformat() if item.start_date else '',
                    item.end_date.isoformat() if item.end_date else '',
                    item.total_cost,
                    item.total_calories,
                    item.created_at.isoformat()
                ])
        
        elif data_type == 'nutrition_logs':
            data = NutritionLog.query.all()
            filename = 'nutrition_logs_export.csv'
            headers = ['id', 'user_id', 'date', 'total_calories', 'total_protein', 'total_carbs', 'total_fat', 'water_intake']
            rows = []
            for item in data:
                rows.append([
                    item.id,
                    item.user_id,
                    item.date.isoformat() if item.date else '',
                    item.total_calories,
                    item.total_protein,
                    item.total_carbs,
                    item.total_fat,
                    item.water_intake
                ])
        
        # Create CSV
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(headers)
        writer.writerows(rows)
        
        # Create response
        output.seek(0)
        response = make_response(output.getvalue())
        response.headers['Content-Disposition'] = f'attachment; filename={filename}'
        response.headers['Content-type'] = 'text/csv'
        
        return response
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error exporting data: {str(e)}")
        return jsonify({'message': 'Failed to export data'}), 500

# API Routes - Inventory Management

# HELPER FUNCTIONS FOR INVENTORY
def validate_quantity(quantity):
    """Validate quantity is positive number"""
    try:
        qty = float(quantity)
        if qty <= 0:
            raise ValueError("Quantity must be greater than 0")
        return qty
    except (ValueError, TypeError) as e:
        raise ValueError(f"Invalid quantity: {str(e)}")

def validate_expiry_date(expiry_date_str):
    """Validate and convert expiry date string"""
    if not expiry_date_str:
        return None
    try:
        if isinstance(expiry_date_str, str):
            return datetime.fromisoformat(expiry_date_str).date()
        elif isinstance(expiry_date_str, datetime):
            return expiry_date_str.date()
        else:
            return expiry_date_str
    except ValueError as e:
        raise ValueError(f"Invalid date format: {str(e)}")

def check_and_create_inventory_alerts(user_id, inventory_item):
    """
    Check and create alerts for inventory item - prevents duplicates and ensures clean logic
    """
    try:
        if not inventory_item or not inventory_item.id:
            return
        
        alerts_created = []
        today = datetime.utcnow().date()
        
        # LOW STOCK ALERT
        if inventory_item.quantity <= inventory_item.min_threshold:
            existing_low_stock = InventoryAlert.query.filter_by(
                user_id=user_id,
                inventory_item_id=inventory_item.id,
                alert_type='low_stock',
                is_resolved=False
            ).first()
            
            if not existing_low_stock:
                low_stock_alert = InventoryAlert(
                    user_id=user_id,
                    inventory_item_id=inventory_item.id,
                    alert_type='low_stock',
                    message=f'Low stock: {inventory_item.product.name if inventory_item.product else "Product"} has only {inventory_item.quantity} {inventory_item.unit} (Min: {inventory_item.min_threshold})'
                )
                db.session.add(low_stock_alert)
                alerts_created.append(low_stock_alert)
                app.logger.info(f"Created low stock alert for inventory item {inventory_item.id}")
        else:
            # Resolve low stock alert if quantity is above threshold
            low_stock_alerts = InventoryAlert.query.filter_by(
                user_id=user_id,
                inventory_item_id=inventory_item.id,
                alert_type='low_stock',
                is_resolved=False
            ).all()
            for alert in low_stock_alerts:
                alert.is_resolved = True
        
        # EXPIRY DATE ALERTS
        if inventory_item.expiry_date:
            days_until_expiry = (inventory_item.expiry_date - today).days
            
            if days_until_expiry < 0:
                # EXPIRED ALERT
                existing_expired = InventoryAlert.query.filter_by(
                    user_id=user_id,
                    inventory_item_id=inventory_item.id,
                    alert_type='expired',
                    is_resolved=False
                ).first()
                
                if not existing_expired:
                    expired_alert = InventoryAlert(
                        user_id=user_id,
                        inventory_item_id=inventory_item.id,
                        alert_type='expired',
                        message=f'EXPIRED: {inventory_item.product.name if inventory_item.product else "Product"} expired on {inventory_item.expiry_date.strftime("%Y-%m-%d")} (overdue by {abs(days_until_expiry)} days)'
                    )
                    db.session.add(expired_alert)
                    alerts_created.append(expired_alert)
                    app.logger.warning(f"Created expired alert for inventory item {inventory_item.id}")
                
                # Resolve expiring_soon alert if expired
                expiring_alerts = InventoryAlert.query.filter_by(
                    user_id=user_id,
                    inventory_item_id=inventory_item.id,
                    alert_type='expiring_soon',
                    is_resolved=False
                ).all()
                for alert in expiring_alerts:
                    alert.is_resolved = True
            
            elif 0 <= days_until_expiry <= 3:
                # EXPIRING SOON ALERT
                existing_expiring = InventoryAlert.query.filter_by(
                    user_id=user_id,
                    inventory_item_id=inventory_item.id,
                    alert_type='expiring_soon',
                    is_resolved=False
                ).first()
                
                if not existing_expiring:
                    expiring_alert = InventoryAlert(
                        user_id=user_id,
                        inventory_item_id=inventory_item.id,
                        alert_type='expiring_soon',
                        message=f'Expiring soon: {inventory_item.product.name if inventory_item.product else "Product"} expires in {days_until_expiry} days ({inventory_item.expiry_date.strftime("%Y-%m-%d")})'
                    )
                    db.session.add(expiring_alert)
                    alerts_created.append(expiring_alert)
                    app.logger.info(f"Created expiring soon alert for inventory item {inventory_item.id}")
                
                # Resolve expired alert if no longer expired
                expired_alerts = InventoryAlert.query.filter_by(
                    user_id=user_id,
                    inventory_item_id=inventory_item.id,
                    alert_type='expired',
                    is_resolved=False
                ).all()
                for alert in expired_alerts:
                    alert.is_resolved = True
            
            else:
                # Resolve both expiring and expired alerts if item is fresh
                old_alerts = InventoryAlert.query.filter(
                    InventoryAlert.user_id == user_id,
                    InventoryAlert.inventory_item_id == inventory_item.id,
                    InventoryAlert.alert_type.in_(['expiring_soon', 'expired']),
                    InventoryAlert.is_resolved == False
                ).all()
                for alert in old_alerts:
                    alert.is_resolved = True

        # Create notifications for new alerts
        for alert in alerts_created:
            notification = Notification(
                user_id=user_id,
                title=f'Inventory Alert - {alert.alert_type.replace("_", " ").title()}',
                message=alert.message,
                type='warning'
            )
            db.session.add(notification)
        
        db.session.commit()
    
    except Exception as e:
        app.logger.error(f"Error in check_and_create_inventory_alerts: {str(e)}")
        db.session.rollback()


# ADMIN INVENTORY ROUTES

@app.route('/api/admin/inventory', methods=['GET'])
@jwt_required()
@admin_required
def admin_inventory():
    """Admin view of all users' inventory items with comprehensive filtering"""
    try:
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('per_page', 20, type=int), 100)
        user_id = request.args.get('user_id', type=int)
        category = request.args.get('category')
        location = request.args.get('location')
        low_stock = request.args.get('low_stock', 'false').lower() == 'true'
        expiring_soon = request.args.get('expiring_soon', 'false').lower() == 'true'
        expired = request.args.get('expired', 'false').lower() == 'true'
        search = request.args.get('search')
        
        query = InventoryItem.query.filter_by(is_active=True)
        
        # Filter by specific user if provided
        if user_id:
            user = User.query.get(user_id)
            if not user:
                return jsonify({'message': 'User not found'}), 404
            query = query.filter_by(user_id=user_id)
        
        # Apply filters
        if category:
            query = query.join(FoodProduct).filter(FoodProduct.category.ilike(f'%{category}%'))
        
        if location:
            query = query.filter(InventoryItem.location.ilike(f'%{location}%'))
        
        if search:
            query = query.join(FoodProduct).filter(
                or_(
                    FoodProduct.name.ilike(f'%{search}%'),
                    FoodProduct.category.ilike(f'%{search}%')
                )
            )
        
        if low_stock:
            query = query.filter(InventoryItem.quantity <= InventoryItem.min_threshold)
        
        if expiring_soon:
            soon_date = datetime.utcnow().date() + timedelta(days=7)
            query = query.filter(
                and_(
                    InventoryItem.expiry_date <= soon_date,
                    InventoryItem.expiry_date >= datetime.utcnow().date()
                )
            )
        
        if expired:
            query = query.filter(InventoryItem.expiry_date < datetime.utcnow().date())
        
        # Get paginated results
        items = query.order_by(InventoryItem.updated_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'message': 'Inventory items retrieved successfully',
            'items': [item.to_dict() for item in items.items],
            'pagination': {
                'page': items.page,
                'per_page': items.per_page,
                'total': items.total,
                'pages': items.pages,
                'has_next': items.has_next,
                'has_prev': items.has_prev
            }
        })
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error in admin_inventory: {str(e)}")
        return jsonify({'message': 'Failed to retrieve inventory', 'error': str(e)}), 500

@app.route('/api/admin/inventory/summary', methods=['GET'])
@jwt_required()
@admin_required
def admin_inventory_summary():
    """Get inventory summary statistics for all users"""
    try:
        today = datetime.utcnow().date()
        soon_date = today + timedelta(days=7)
        
        # Overall statistics
        total_items = InventoryItem.query.filter_by(is_active=True).count()
        low_stock_items = InventoryItem.query.filter(
            InventoryItem.quantity <= InventoryItem.min_threshold,
            InventoryItem.is_active == True
        ).count()
        expiring_items = InventoryItem.query.filter(
            InventoryItem.expiry_date <= soon_date,
            InventoryItem.expiry_date >= today,
            InventoryItem.is_active == True
        ).count()
        expired_items = InventoryItem.query.filter(
            InventoryItem.expiry_date < today,
            InventoryItem.is_active == True
        ).count()
        
        # Per-user statistics
        users_stats = db.session.query(
            User.id,
            User.username,
            User.email,
            func.count(InventoryItem.id).label('total_items'),
            func.sum(case((InventoryItem.quantity <= InventoryItem.min_threshold, 1), else_=0)).label('low_stock'),
            func.sum(case((and_(InventoryItem.expiry_date <= soon_date, InventoryItem.expiry_date >= today), 1), else_=0)).label('expiring_soon'),
            func.sum(case((InventoryItem.expiry_date < today, 1), else_=0)).label('expired')
        ).outerjoin(InventoryItem, and_(User.id == InventoryItem.user_id, InventoryItem.is_active == True))\
         .filter(User.is_admin == False)\
         .group_by(User.id, User.username, User.email)\
         .all()
        
        user_summaries = []
        for stat in users_stats:
            if stat.total_items and stat.total_items > 0:
                user_summaries.append({
                    'user_id': stat.id,
                    'username': stat.username,
                    'email': stat.email,
                    'total_items': stat.total_items or 0,
                    'low_stock': stat.low_stock or 0,
                    'expiring_soon': stat.expiring_soon or 0,
                    'expired': stat.expired or 0,
                    'needs_attention': bool((stat.low_stock or 0) + (stat.expiring_soon or 0) + (stat.expired or 0) > 0)
                })
        
        return jsonify({
            'message': 'Inventory summary retrieved successfully',
            'overall': {
                'total_items': total_items,
                'low_stock': low_stock_items,
                'expiring_soon': expiring_items,
                'expired': expired_items,
                'users_with_inventory': len(user_summaries)
            },
            'users': user_summaries
        })
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error in admin_inventory_summary: {str(e)}")
        return jsonify({'message': 'Failed to retrieve summary', 'error': str(e)}), 500

@app.route('/api/admin/inventory/users', methods=['GET'])
@jwt_required()
@admin_required
def admin_inventory_users():
    """Get list of users for inventory management"""
    try:
        # Get all users (not just those with inventory)
        users = User.query.filter_by(is_admin=False).all()
        
        # Get inventory stats for each user
        user_stats = []
        for user in users:
            inventory_count = InventoryItem.query.filter_by(user_id=user.id, is_active=True).count()
            low_stock_count = InventoryItem.query.filter(
                InventoryItem.user_id == user.id,
                InventoryItem.is_active == True,
                InventoryItem.quantity <= InventoryItem.min_threshold
            ).count()
            
            today = datetime.utcnow().date()
            soon_date = today + timedelta(days=7)
            expiring_count = InventoryItem.query.filter(
                InventoryItem.user_id == user.id,
                InventoryItem.is_active == True,
                InventoryItem.expiry_date <= soon_date,
                InventoryItem.expiry_date >= today
            ).count()
            
            user_stats.append({
                'user_id': user.id,
                'username': user.username,
                'email': user.email,
                'total_items': inventory_count,
                'low_stock_items': low_stock_count,
                'expiring_items': expiring_count
            })
        
        return jsonify({
            'users': user_stats
        })
    except SQLAlchemyError as e:
        app.logger.error(f"Database error in admin_inventory_users: {str(e)}")
        return jsonify({'message': 'Failed to retrieve inventory users', 'error': str(e)}), 500

@app.route('/api/admin/inventory/add', methods=['POST'])
@jwt_required()
@admin_required
def admin_add_inventory_item():
    """Admin adds or updates inventory item for a user"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['user_id', 'product_id', 'quantity', 'unit']
        for field in required_fields:
            if field not in data:
                return jsonify({'message': f'Missing required field: {field}'}), 400
        
        # Validate quantity
        try:
            quantity = validate_quantity(data['quantity'])
        except ValueError as e:
            return jsonify({'message': str(e)}), 400
        
        # Check if user exists
        target_user = User.query.get(data['user_id'])
        if not target_user:
            return jsonify({'message': 'User not found'}), 404
        
        # Check if product exists
        product = FoodProduct.query.get(data['product_id'])
        if not product:
            return jsonify({'message': 'Product not found'}), 404
        
        # Validate expiry date if provided
        try:
            expiry_date = validate_expiry_date(data.get('expiry_date'))
        except ValueError as e:
            return jsonify({'message': str(e)}), 400
        
        # Check if item already exists
        existing_item = InventoryItem.query.filter_by(
            user_id=data['user_id'],
            product_id=data['product_id'],
            is_active=True
        ).first()
        
        if existing_item:
            # Update existing item
            old_quantity = existing_item.quantity
            existing_item.quantity = quantity
            existing_item.unit = data['unit']
            existing_item.min_threshold = float(data.get('min_threshold', 1))
            existing_item.expiry_date = expiry_date
            existing_item.location = data.get('location', existing_item.location or 'Pantry')
            existing_item.notes = data.get('notes', existing_item.notes)
            existing_item.updated_at = datetime.utcnow()
            
            db.session.commit()
            check_and_create_inventory_alerts(data['user_id'], existing_item)
            
            app.logger.info(f"Admin updated inventory item {existing_item.id} for user {data['user_id']} (quantity: {old_quantity} -> {quantity})")
            
            return jsonify({
                'message': 'Inventory item updated successfully',
                'item': existing_item.to_dict()
            })
        else:
            # Create new inventory item
            item = InventoryItem(
                user_id=data['user_id'],
                product_id=data['product_id'],
                quantity=quantity,
                unit=data['unit'],
                min_threshold=float(data.get('min_threshold', 1)),
                expiry_date=expiry_date,
                location=data.get('location', 'Pantry'),
                notes=data.get('notes', 'Added by admin'),
                is_active=True
            )
            
            db.session.add(item)
            db.session.commit()
            check_and_create_inventory_alerts(data['user_id'], item)
            
            # Notify user
            create_notification(
                data['user_id'],
                'Inventory Item Added',
                f'Admin has added {product.name} to your inventory ({quantity} {data["unit"]}).',
                'info'
            )
            
            app.logger.info(f"Admin added new inventory item {item.id} for user {data['user_id']}")
            
            return jsonify({
                'message': 'Inventory item added successfully',
                'item': item.to_dict()
            }), 201
    
    except ValueError as e:
        app.logger.error(f"Validation error in admin_add_inventory_item: {str(e)}")
        return jsonify({'message': f'Invalid data: {str(e)}'}), 400
    except SQLAlchemyError as e:
        app.logger.error(f"Database error in admin_add_inventory_item: {str(e)}")
        db.session.rollback()
        return jsonify({'message': 'Failed to add inventory item', 'error': str(e)}), 500

@app.route('/api/admin/inventory/bulk-update', methods=['POST'])
@jwt_required()
@admin_required
def admin_bulk_update_inventory():
    """Admin bulk update inventory items"""
    try:
        data = request.get_json()
        
        if not data or 'items' not in data or not isinstance(data['items'], list):
            return jsonify({'message': 'Items array is required'}), 400
        
        if len(data['items']) == 0:
            return jsonify({'message': 'No items to update'}), 400
        
        updated_count = 0
        failed_count = 0
        errors = []
        
        for item_data in data['items']:
            try:
                item_id = item_data.get('id')
                if not item_id:
                    failed_count += 1
                    errors.append('Item ID is required')
                    continue
                
                item = InventoryItem.query.filter_by(id=item_id, is_active=True).first()
                if not item:
                    failed_count += 1
                    errors.append(f'Item {item_id} not found')
                    continue
                
                # Update fields
                if 'quantity' in item_data:
                    item.quantity = validate_quantity(item_data['quantity'])
                if 'unit' in item_data:
                    item.unit = item_data['unit']
                if 'min_threshold' in item_data:
                    item.min_threshold = float(item_data['min_threshold'])
                if 'expiry_date' in item_data:
                    item.expiry_date = validate_expiry_date(item_data['expiry_date'])
                if 'location' in item_data:
                    item.location = item_data['location']
                if 'notes' in item_data:
                    item.notes = item_data['notes']
                
                item.updated_at = datetime.utcnow()
                updated_count += 1
            
            except (ValueError, KeyError) as e:
                failed_count += 1
                errors.append(f'Error updating item {item_data.get("id")}: {str(e)}')
        
        db.session.commit()
        
        # Check alerts for updated items
        for item_data in data['items']:
            if 'id' in item_data:
                item = InventoryItem.query.filter_by(id=item_data['id']).first()
                if item:
                    check_and_create_inventory_alerts(item.user_id, item)
        
        app.logger.info(f"Admin bulk updated {updated_count} inventory items (failed: {failed_count})")
        
        return jsonify({
            'message': 'Bulk update completed',
            'updated': updated_count,
            'failed': failed_count,
            'errors': errors if errors else None
        })
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error in admin_bulk_update_inventory: {str(e)}")
        db.session.rollback()
        return jsonify({'message': 'Failed to bulk update inventory', 'error': str(e)}), 500

@app.route('/api/admin/inventory/send-alert', methods=['POST'])
@jwt_required()
@admin_required
def admin_send_inventory_alert():
    """Admin sends inventory alert to one or more users"""
    try:
        data = request.get_json()
        
        required_fields = ['message', 'alert_type']
        for field in required_fields:
            if field not in data:
                return jsonify({'message': f'Missing required field: {field}'}), 400
        
        # Validate alert type
        valid_types = ['low_stock', 'expiring_soon', 'expired', 'restock', 'general']
        if data['alert_type'] not in valid_types:
            return jsonify({'message': f'Invalid alert type. Must be one of: {", ".join(valid_types)}'}), 400
        
        # Get target users
        user_ids = []
        if data.get('send_to_all', False):
            users = User.query.filter_by(is_admin=False).all()
            user_ids = [u.id for u in users]
        elif 'user_id' in data:
            user_ids = [data['user_id']]
        elif 'user_ids' in data:
            user_ids = data['user_ids']
        
        if not user_ids:
            return jsonify({'message': 'No users specified'}), 400
        
        alerts_created = 0
        for uid in user_ids:
            user = User.query.get(uid)
            if not user:
                continue
            
            # Create inventory alert
            alert = InventoryAlert(
                user_id=uid,
                inventory_item_id=data.get('inventory_item_id'),
                alert_type=data['alert_type'],
                message=data['message']
            )
            db.session.add(alert)
            
            # Create notification
            create_notification(
                uid,
                f'Inventory Alert - {data["alert_type"].replace("_", " ").title()}',
                data['message'],
                'warning'
            )
            alerts_created += 1
        
        db.session.commit()
        
        app.logger.info(f"Admin sent inventory alert to {alerts_created} users (type: {data['alert_type']})")
        
        return jsonify({
            'message': f'Alert sent to {alerts_created} users',
            'alerts_count': alerts_created
        }), 201
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error in admin_send_inventory_alert: {str(e)}")
        db.session.rollback()
        return jsonify({'message': 'Failed to send alert', 'error': str(e)}), 500

@app.route('/api/admin/inventory/send-bulk-alert', methods=['POST'])
@jwt_required()
@admin_required
def admin_send_inventory_bulk_alert():
    return admin_send_inventory_alert()


@app.route('/api/admin/inventory/alerts/<int:alert_id>', methods=['PUT', 'DELETE'])
@jwt_required()
@admin_required
def admin_manage_inventory_alert(alert_id):
    """Admin can update/resolve or delete a specific inventory alert."""
    try:
        alert = InventoryAlert.query.get(alert_id)
        if not alert:
            return jsonify({'message': 'Alert not found'}), 404

        if request.method == 'DELETE':
            db.session.delete(alert)
            db.session.commit()
            return jsonify({'message': 'Alert deleted successfully'})

        data = request.get_json() or {}
        if 'message' in data:
            alert.message = str(data.get('message') or alert.message)
        if 'alert_type' in data:
            alert.alert_type = str(data.get('alert_type') or alert.alert_type)
        if 'is_read' in data:
            alert.is_read = bool(data.get('is_read'))
        if 'is_resolved' in data:
            alert.is_resolved = bool(data.get('is_resolved'))

        db.session.commit()
        return jsonify({'message': 'Alert updated successfully', 'alert': alert.to_dict()})
    except SQLAlchemyError as e:
        db.session.rollback()
        app.logger.error(f"Database error in admin_manage_inventory_alert: {str(e)}")
        return jsonify({'message': 'Failed to manage alert', 'error': str(e)}), 500

@app.route('/api/admin/inventory/users/<int:user_id>/meals', methods=['GET'])
@jwt_required()
@admin_required
def admin_get_user_meals_for_inventory(user_id):
    """Admin gets all meals for a user to extract ingredients for inventory"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'message': 'User not found'}), 404
        
        # Get all meal plans for the user
        meal_plans = MealPlan.query.filter_by(user_id=user_id, is_active=True).all()
        
        meals_data = []
        for plan in meal_plans:
            if plan.meals:
                try:
                    meals = json.loads(plan.meals)
                    for date, day_meals in meals.items():
                        for meal_type, meal_data in day_meals.items():
                            if isinstance(meal_data, dict) and 'ingredients' in meal_data:
                                meals_data.append({
                                    'plan_id': plan.id,
                                    'plan_name': plan.name,
                                    'date': date,
                                    'meal_type': meal_type,
                                    'meal_name': meal_data.get('name', f'{meal_type.title()} on {date}'),
                                    'ingredients': meal_data.get('ingredients', []),
                                    'nutrition_info': meal_data.get('nutrition_info', {}),
                                    'cost': meal_data.get('cost', 0)
                                })
                except (json.JSONDecodeError, TypeError):
                    continue
        
        return jsonify({
            'message': 'User meals retrieved successfully',
            'user': {'id': user.id, 'username': user.username, 'email': user.email},
            'meals': meals_data,
            'total_meals': len(meals_data)
        })
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error getting user meals: {str(e)}")
        return jsonify({'message': 'Failed to retrieve user meals', 'error': str(e)}), 500

@app.route('/api/admin/inventory/extract-from-meals', methods=['POST'])
@jwt_required()
@admin_required
def admin_extract_ingredients_from_meals():
    """Admin extracts ingredients from selected meals and adds to user inventory"""
    try:
        data = request.get_json()
        
        required_fields = ['user_id', 'meal_selections']
        for field in required_fields:
            if field not in data:
                return jsonify({'message': f'Missing required field: {field}'}), 400
        
        user_id = data['user_id']
        meal_selections = data['meal_selections']  # List of meal objects with ingredients
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({'message': 'User not found'}), 404
        
        # Aggregate ingredients from selected meals
        ingredient_aggregates = {}  # {ingredient_name: {'quantity': total_qty, 'unit': unit, 'meals': []}}
        
        for meal in meal_selections:
            meal_name = meal.get('meal_name', 'Unknown meal')
            ingredients = meal.get('ingredients', [])
            
            for ingredient in ingredients:
                if isinstance(ingredient, dict):
                    name = ingredient.get('name', '').strip()
                    quantity = ingredient.get('quantity', 0)
                    unit = ingredient.get('unit', 'pieces')
                    
                    if name:
                        if name not in ingredient_aggregates:
                            ingredient_aggregates[name] = {
                                'quantity': 0,
                                'unit': unit,
                                'meals': []
                            }
                        
                        # Try to aggregate quantities (simple addition for now)
                        try:
                            ingredient_aggregates[name]['quantity'] += float(quantity)
                        except (ValueError, TypeError):
                            ingredient_aggregates[name]['quantity'] += 1
                        
                        if meal_name not in ingredient_aggregates[name]['meals']:
                            ingredient_aggregates[name]['meals'].append(meal_name)
        
        # Convert aggregated ingredients to inventory items
        inventory_items = []
        for ingredient_name, data in ingredient_aggregates.items():
            # Try to find existing product or create a placeholder
            product = FoodProduct.query.filter(
                FoodProduct.name.ilike(f'%{ingredient_name}%')
            ).first()
            
            if not product:
                # Create a basic product entry for the ingredient
                product = FoodProduct(
                    name=ingredient_name,
                    category='ingredients',
                    ingredients=json.dumps([{'name': ingredient_name, 'quantity': data['quantity'], 'unit': data['unit'], 'health_color': 'green'}]),
                    nutrition_info=json.dumps({}),
                    health_score=80,
                    processed_level=1,
                    data_source='meal_extraction'
                )
                db.session.add(product)
                db.session.flush()  # Get the ID
            
            # Check if user already has this in inventory
            existing_item = InventoryItem.query.filter_by(
                user_id=user_id,
                product_id=product.id,
                is_active=True
            ).first()
            
            if existing_item:
                # Update existing item
                existing_item.quantity += data['quantity']
                existing_item.notes = f"Updated from meals: {', '.join(data['meals'])}"
                existing_item.updated_at = datetime.utcnow()
                inventory_items.append(existing_item)
            else:
                # Create new inventory item
                inventory_item = InventoryItem(
                    user_id=user_id,
                    product_id=product.id,
                    quantity=data['quantity'],
                    unit=data['unit'],
                    notes=f"Added from meals: {', '.join(data['meals'])}"
                )
                db.session.add(inventory_item)
                inventory_items.append(inventory_item)
        
        db.session.commit()
        
        # Create notification for user
        create_notification(
            user_id,
            'Inventory Updated',
            f'Admin added {len(inventory_items)} ingredients to your inventory from your meal plans.',
            'info'
        )
        
        app.logger.info(f"Admin extracted {len(inventory_items)} ingredients from meals for user {user_id}")
        
        return jsonify({
            'message': f'Successfully added {len(inventory_items)} ingredients to user inventory',
            'items_added': len(inventory_items),
            'inventory_items': [item.to_dict() for item in inventory_items]
        }), 201
    
    except SQLAlchemyError as e:
        db.session.rollback()
        app.logger.error(f"Database error in extract_ingredients_from_meals: {str(e)}")
        return jsonify({'message': 'Failed to extract ingredients', 'error': str(e)}), 500

@app.route('/api/admin/inventory/<int:item_id>/delete', methods=['DELETE'])
@jwt_required()
@admin_required
def admin_delete_inventory_item(item_id):
    """Admin soft delete inventory item"""
    try:
        item = InventoryItem.query.filter_by(id=item_id, is_active=True).first()
        if not item:
            return jsonify({'message': 'Inventory item not found'}), 404
        
        item.is_active = False
        db.session.commit()
        
        app.logger.info(f"Admin deleted inventory item {item_id} for user {item.user_id}")
        
        return jsonify({'message': 'Inventory item deleted successfully'})
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error in admin_delete_inventory_item: {str(e)}")
        db.session.rollback()
        return jsonify({'message': 'Failed to delete inventory item', 'error': str(e)}), 500


# USER INVENTORY ROUTES

@app.route('/api/inventory', methods=['GET', 'POST'])
@jwt_required()
def user_inventory():
    """Get inventory items for current user, or add items (admin only)"""
    user_id = int(get_jwt_identity())
    
    if request.method == 'GET':
        try:
            # Get query parameters
            page = request.args.get('page', 1, type=int)
            per_page = min(request.args.get('per_page', 20, type=int), 100)
            category = request.args.get('category')
            location = request.args.get('location')
            low_stock = request.args.get('low_stock', 'false').lower() == 'true'
            expiring_soon = request.args.get('expiring_soon', 'false').lower() == 'true'
            expired = request.args.get('expired', 'false').lower() == 'true'
            search = request.args.get('search')
            
            query = InventoryItem.query.filter_by(user_id=user_id, is_active=True)
            
            # Apply filters
            if category:
                query = query.join(FoodProduct).filter(FoodProduct.category.ilike(f'%{category}%'))
            
            if location:
                query = query.filter(InventoryItem.location.ilike(f'%{location}%'))
            
            if search:
                query = query.join(FoodProduct).filter(
                    or_(
                        FoodProduct.name.ilike(f'%{search}%'),
                        FoodProduct.category.ilike(f'%{search}%')
                    )
                )
            
            today = datetime.utcnow().date()
            
            if low_stock:
                query = query.filter(InventoryItem.quantity <= InventoryItem.min_threshold)
            
            if expiring_soon:
                soon_date = today + timedelta(days=7)
                query = query.filter(
                    and_(
                        InventoryItem.expiry_date <= soon_date,
                        InventoryItem.expiry_date >= today
                    )
                )
            
            if expired:
                query = query.filter(InventoryItem.expiry_date < today)
            
            # Get paginated results
            items = query.order_by(desc(InventoryItem.updated_at)).paginate(
                page=page, per_page=per_page, error_out=False
            )
            
            return jsonify({
                'message': 'Inventory retrieved successfully',
                'items': [item.to_dict() for item in items.items],
                'pagination': {
                    'page': items.page,
                    'per_page': items.per_page,
                    'total': items.total,
                    'pages': items.pages,
                    'has_next': items.has_next,
                    'has_prev': items.has_prev
                }
            })
        
        except SQLAlchemyError as e:
            app.logger.error(f"Database error in user_inventory GET: {str(e)}")
            return jsonify({'message': 'Failed to retrieve inventory', 'error': str(e)}), 500
    
    elif request.method == 'POST':
        user = User.query.get(user_id)
        if not user:
            return jsonify({'message': 'Authentication required'}), 401
        
        try:
            data = request.get_json()
            
            # Validate required fields
            required_fields = ['product_id', 'quantity', 'unit']
            for field in required_fields:
                if field not in data:
                    return jsonify({'message': f'Missing required field: {field}'}), 400
            
            # Validate quantity
            try:
                quantity = validate_quantity(data['quantity'])
            except ValueError as e:
                return jsonify({'message': str(e)}), 400
            
            # Check if product exists
            product = FoodProduct.query.get(data['product_id'])
            if not product:
                return jsonify({'message': 'Product not found'}), 404
            
            # Validate expiry date if provided
            try:
                expiry_date = validate_expiry_date(data.get('expiry_date'))
            except ValueError as e:
                return jsonify({'message': str(e)}), 400
            
            # Check if item already exists in user's inventory
            existing_item = InventoryItem.query.filter_by(
                user_id=user_id,
                product_id=data['product_id'],
                is_active=True
            ).first()
            
            if existing_item:
                # Update existing item
                existing_item.quantity = quantity
                existing_item.unit = data['unit']
                existing_item.min_threshold = float(data.get('min_threshold', 1))
                existing_item.expiry_date = expiry_date
                existing_item.location = data.get('location', existing_item.location or 'Pantry')
                existing_item.notes = data.get('notes', existing_item.notes)
                existing_item.updated_at = datetime.utcnow()
                
                db.session.commit()
                check_and_create_inventory_alerts(user_id, existing_item)
                
                app.logger.info(f"User {user_id} updated inventory item {existing_item.id}")
                
                return jsonify({
                    'message': 'Inventory item updated successfully',
                    'item': existing_item.to_dict()
                })
            else:
                # Create new inventory item
                item = InventoryItem(
                    user_id=user_id,
                    product_id=data['product_id'],
                    quantity=quantity,
                    unit=data['unit'],
                    min_threshold=float(data.get('min_threshold', 1)),
                    expiry_date=expiry_date,
                    location=data.get('location', 'Pantry'),
                    notes=data.get('notes'),
                    is_active=True
                )
                
                db.session.add(item)
                db.session.commit()
                check_and_create_inventory_alerts(user_id, item)
                
                app.logger.info(f"User {user_id} added new inventory item {item.id}")
                
                return jsonify({
                    'message': 'Inventory item added successfully',
                    'item': item.to_dict()
                }), 201
        
        except ValueError as e:
            app.logger.error(f"Validation error in user_inventory POST: {str(e)}")
            return jsonify({'message': f'Invalid data: {str(e)}'}), 400
        except SQLAlchemyError as e:
            app.logger.error(f"Database error in user_inventory POST: {str(e)}")
            db.session.rollback()
            return jsonify({'message': 'Failed to add inventory item', 'error': str(e)}), 500

@app.route('/api/inventory/<int:item_id>', methods=['GET', 'PUT', 'DELETE'])
@jwt_required()
def inventory_item(item_id):
    """Get, update, or delete specific inventory item for current user"""
    user_id = int(int(get_jwt_identity()))
    
    # Get the item
    item = InventoryItem.query.filter_by(id=item_id, user_id=user_id, is_active=True).first()
    if not item:
        return jsonify({'message': 'Inventory item not found'}), 404
    
    if request.method == 'GET':
        return jsonify({
            'message': 'Inventory item retrieved successfully',
            'item': item.to_dict()
        })
    
    if request.method == 'PUT':
        try:
            data = request.get_json()
            
            # Validate and update fields
            if 'quantity' in data:
                item.quantity = validate_quantity(data['quantity'])
            if 'unit' in data:
                item.unit = data['unit']
            if 'min_threshold' in data:
                item.min_threshold = float(data['min_threshold'])
            if 'expiry_date' in data:
                item.expiry_date = validate_expiry_date(data['expiry_date'])
            if 'location' in data:
                item.location = data['location']
            if 'notes' in data:
                item.notes = data['notes']
            
            item.updated_at = datetime.utcnow()
            db.session.commit()
            check_and_create_inventory_alerts(user_id, item)
            
            app.logger.info(f"User {user_id} updated inventory item {item_id}")
            
            return jsonify({
                'message': 'Inventory item updated successfully',
                'item': item.to_dict()
            })
        
        except ValueError as e:
            app.logger.error(f"Validation error in inventory_item PUT: {str(e)}")
            return jsonify({'message': str(e)}), 400
        except SQLAlchemyError as e:
            app.logger.error(f"Database error in inventory_item PUT: {str(e)}")
            db.session.rollback()
            return jsonify({'message': 'Failed to update inventory item', 'error': str(e)}), 500
    
    elif request.method == 'DELETE':
        try:
            # Soft delete
            item.is_active = False
            db.session.commit()
            
            app.logger.info(f"User {user_id} deleted inventory item {item_id}")
            
            return jsonify({'message': 'Inventory item removed successfully'})
        
        except SQLAlchemyError as e:
            app.logger.error(f"Database error in inventory_item DELETE: {str(e)}")
            db.session.rollback()
            return jsonify({'message': 'Failed to remove inventory item', 'error': str(e)}), 500

@app.route('/api/inventory/alerts', methods=['GET'])
@jwt_required()
def inventory_alerts():
    """Get inventory alerts for current user"""
    user_id = int(int(get_jwt_identity()))
    unread_only = request.args.get('unread_only', 'false').lower() == 'true'
    
    try:
        # Get unresolved alerts
        query = InventoryAlert.query.filter_by(
            user_id=user_id,
            is_resolved=False
        )
        if unread_only:
            query = query.filter_by(is_read=False)
        alerts = query.order_by(desc(InventoryAlert.created_at)).all()
        
        return jsonify({
            'message': 'Alerts retrieved successfully',
            'alerts': [alert.to_dict() for alert in alerts],
            'total_alerts': len(alerts),
            'unread_count': len([a for a in alerts if not a.is_read])
        })
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error in inventory_alerts: {str(e)}")
        return jsonify({'message': 'Failed to retrieve alerts', 'error': str(e)}), 500

@app.route('/api/inventory/alerts/<int:alert_id>/read', methods=['PUT'])
@jwt_required()
def mark_inventory_alert_read(alert_id):
    """Mark inventory alert as read"""
    user_id = int(int(get_jwt_identity()))
    
    try:
        alert = InventoryAlert.query.filter_by(id=alert_id, user_id=user_id).first()
        if not alert:
            return jsonify({'message': 'Alert not found'}), 404
        
        alert.is_read = True
        db.session.commit()
        
        app.logger.info(f"User {user_id} marked alert {alert_id} as read")
        
        return jsonify({'message': 'Alert marked as read'})
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error in mark_inventory_alert_read: {str(e)}")
        db.session.rollback()
        return jsonify({'message': 'Failed to mark alert as read', 'error': str(e)}), 500

@app.route('/api/inventory/alerts/<int:alert_id>/resolve', methods=['PUT'])
@jwt_required()
def resolve_inventory_alert(alert_id):
    """Resolve inventory alert"""
    user_id = int(int(get_jwt_identity()))
    
    try:
        alert = InventoryAlert.query.filter_by(id=alert_id, user_id=user_id).first()
        if not alert:
            return jsonify({'message': 'Alert not found'}), 404
        
        alert.is_resolved = True
        db.session.commit()
        
        app.logger.info(f"User {user_id} resolved alert {alert_id}")
        
        return jsonify({'message': 'Alert resolved successfully'})
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error in resolve_inventory_alert: {str(e)}")
        db.session.rollback()
        return jsonify({'message': 'Failed to resolve alert', 'error': str(e)}), 500

@app.route('/api/inventory/stats', methods=['GET'])
@jwt_required()
def inventory_stats():
    """Get inventory statistics for current user"""
    user_id = int(int(get_jwt_identity()))
    
    try:
        today = datetime.utcnow().date()
        soon_date = today + timedelta(days=7)
        
        total_items = InventoryItem.query.filter_by(user_id=user_id, is_active=True).count()
        low_stock = InventoryItem.query.filter(
            InventoryItem.user_id == user_id,
            InventoryItem.quantity <= InventoryItem.min_threshold,
            InventoryItem.is_active == True
        ).count()
        expiring_soon = InventoryItem.query.filter(
            InventoryItem.user_id == user_id,
            InventoryItem.expiry_date <= soon_date,
            InventoryItem.expiry_date >= today,
            InventoryItem.is_active == True
        ).count()
        expired = InventoryItem.query.filter(
            InventoryItem.user_id == user_id,
            InventoryItem.expiry_date < today,
            InventoryItem.is_active == True
        ).count()
        
        # Get categories
        categories = db.session.query(
            FoodProduct.category,
            func.count(InventoryItem.id).label('count')
        ).join(FoodProduct, FoodProduct.id == InventoryItem.product_id)\
         .filter(InventoryItem.user_id == user_id, InventoryItem.is_active == True)\
         .group_by(FoodProduct.category)\
         .all()
        
        category_summary = [{'category': cat[0], 'count': cat[1]} for cat in categories]
        
        return jsonify({
            'message': 'Statistics retrieved successfully',
            'stats': {
                'total_items': total_items,
                'low_stock': low_stock,
                'expiring_soon': expiring_soon,
                'expired': expired,
                'categories': category_summary,
                'needs_attention': low_stock + expiring_soon + expired > 0
            }
        })
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error in inventory_stats: {str(e)}")
        return jsonify({'message': 'Failed to retrieve statistics', 'error': str(e)}), 500




# API Routes - Admin: User Meal & Ingredient Management
@app.route('/api/admin/users/<int:user_id>/meals', methods=['GET'])
@jwt_required()
@admin_required
def admin_view_user_meals(user_id):
    """Admin views all meals generated by a specific user with extracted ingredients"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'message': 'User not found'}), 404
        
        # Get all meal plans for this user
        meal_plans = MealPlan.query.filter_by(user_id=user_id, is_active=True).order_by(
            desc(MealPlan.created_at)
        ).all()
        
        all_meals = []
        all_ingredients = []
        ingredient_set = set()
        
        for plan in meal_plans:
            meals_data = json.loads(plan.meals) if plan.meals else {}
            
            for date, day_meals in meals_data.items():
                for meal_type, meal_data in day_meals.items():
                    if isinstance(meal_data, dict):
                        meal_info = {
                            'date': date,
                            'meal_type': meal_type,
                            'name': meal_data.get('name', 'Unknown'),
                            'plan_name': plan.name
                        }
                        all_meals.append(meal_info)
                        
                        # Extract ingredients
                        if 'ingredients' in meal_data:
                            for ingredient in meal_data.get('ingredients', []):
                                if ingredient:
                                    ingredient_name = ingredient.get('name', '').strip().lower()
                                    if ingredient_name and ingredient_name not in ingredient_set:
                                        ingredient_set.add(ingredient_name)
                                        all_ingredients.append({
                                            'name': ingredient_name,
                                            'quantity': ingredient.get('quantity', 0),
                                            'unit': ingredient.get('unit', 'pieces'),
                                            'from_meal': meal_data.get('name', 'Unknown'),
                                            'from_date': date
                                        })
        
        return jsonify({
            'message': 'User meals retrieved successfully',
            'user': {'id': user.id, 'username': user.username, 'email': user.email},
            'total_meals': len(all_meals),
            'total_unique_ingredients': len(all_ingredients),
            'meals': all_meals,
            'ingredients': all_ingredients
        })
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error getting user meals: {str(e)}")
        return jsonify({'message': 'Failed to retrieve user meals', 'error': str(e)}), 500

@app.route('/api/admin/users/<int:user_id>/ingredients/add', methods=['POST'])
@jwt_required()
@admin_required
def admin_add_ingredients_to_user_inventory(user_id):
    """Admin adds extracted ingredients from user's meals to their inventory"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'message': 'User not found'}), 404
        
        data = request.get_json()
        ingredients_to_add = data.get('ingredients', [])
        
        if not ingredients_to_add:
            return jsonify({'message': 'No ingredients provided'}), 400
        
        added_items = []
        failed_items = []
        expiry_date = datetime.utcnow().date() + timedelta(days=7)  # Fresh ingredients
        
        for ingredient_data in ingredients_to_add:
            try:
                ingredient_name = ingredient_data.get('name', '').strip().lower()
                quantity = float(ingredient_data.get('quantity', 1))
                unit = ingredient_data.get('unit', 'pieces')
                
                if not ingredient_name:
                    failed_items.append({'ingredient': ingredient_data, 'reason': 'Empty name'})
                    continue
                
                # Find or create product
                product = FoodProduct.query.filter(
                    func.lower(FoodProduct.name).contains(ingredient_name)
                ).first()
                
                if not product:
                    product = FoodProduct(
                        name=ingredient_name.title(),
                        category='Ingredient',
                        ingredients=ingredient_name,
                        nutrition_info=json.dumps({}),
                        health_score=70,
                        processed_level=1,
                        price=0,
                        data_source='admin_ingredient_add'
                    )
                    db.session.add(product)
                    db.session.flush()
                
                # Check if already in inventory
                existing_item = InventoryItem.query.filter_by(
                    user_id=user_id,
                    product_id=product.id,
                    is_active=True
                ).first()
                
                if existing_item:
                    existing_item.quantity += quantity
                    existing_item.expiry_date = expiry_date
                    existing_item.updated_at = datetime.utcnow()
                else:
                    inventory_item = InventoryItem(
                        user_id=user_id,
                        product_id=product.id,
                        quantity=quantity,
                        unit=unit,
                        min_threshold=quantity * 0.2,
                        expiry_date=expiry_date,
                        location='Pantry',
                        notes='Added by admin from meal ingredients',
                        is_active=True
                    )
                    db.session.add(inventory_item)
                
                added_items.append({
                    'name': ingredient_name.title(),
                    'quantity': quantity,
                    'unit': unit
                })
                
                # Check and create alerts
                item_to_check = existing_item if existing_item else inventory_item
                check_and_create_inventory_alerts(user_id, item_to_check)
                
            except Exception as e:
                app.logger.error(f"Error adding ingredient: {str(e)}")
                failed_items.append({'ingredient': ingredient_data, 'reason': str(e)})
        
        db.session.commit()
        
        # Notify user
        if added_items:
            create_notification(
                user.id,
                'Ingredients Added to Inventory',
                f'Admin has added {len(added_items)} ingredients from your meals to your inventory.',
                'info'
            )
        
        return jsonify({
            'message': f'Added {len(added_items)} ingredients to user inventory',
            'added_items': added_items,
            'failed_items': failed_items
        }), 201
    
    except SQLAlchemyError as e:
        db.session.rollback()
        app.logger.error(f"Database error adding ingredients: {str(e)}")
        return jsonify({'message': 'Failed to add ingredients', 'error': str(e)}), 500

# Enhanced Barcode Scanner Endpoint
@app.route('/api/scan-barcode-enhanced', methods=['POST'])
@jwt_required()
def scan_barcode_enhanced():
    """Enhanced barcode scanner with detailed product information"""
    user_id = int(int(get_jwt_identity()))
    
    try:
        data = request.get_json()
        
        if not data or 'barcode' not in data:
            return jsonify({'message': 'Barcode is required'}), 400
        
        barcode = normalize_barcode(data.get('barcode'))
        
        # Validate barcode format
        if not barcode or len(barcode.strip()) < 3:
            return jsonify({
                'success': False,
                'message': 'Invalid barcode format',
                'barcode': barcode
            }), 400
        
        # Log the scan
        scan_record = BarcodeScan(
            user_id=user_id,
            barcode=barcode,
            scan_type='enhanced_lookup'
        )
        
        # Find product by barcode
        product, barcode = find_admin_product_by_barcode(barcode)
        
        if product:
            scan_record.product_id = product.id
            scan_record.success = True
            db.session.add(scan_record)
            db.session.commit()
            
            # Get detailed product info
            nutrition_info = json.loads(product.nutrition_info) if product.nutrition_info else {}
            ingredients_list = product.ingredients
            
            # Try to parse ingredients as JSON for structured display
            try:
                if ingredients_list:
                    ingredients_parsed = json.loads(ingredients_list)
                    if isinstance(ingredients_parsed, list):
                        ingredients_list = ingredients_parsed
            except (json.JSONDecodeError, TypeError):
                pass
            
            # Get alternatives
            alternatives = generate_alternative_products(product, 5)
            
            # Calculate health indicators
            health_indicators = []
            health_score = product.health_score or 50
            fiber = coerce_float(nutrition_info.get('fiber', 0), 0)
            protein = coerce_float(nutrition_info.get('protein', 0), 0)
            sodium = coerce_float(nutrition_info.get('sodium', 0), 0)
            sugars = coerce_float(nutrition_info.get('sugar', nutrition_info.get('sugars', 0)), 0)
            
            if health_score >= 70:
                health_indicators.append({'type': 'positive', 'label': 'Heart Healthy', 'icon': 'heart'})
            if fiber > 3:
                health_indicators.append({'type': 'positive', 'label': 'High Fiber', 'icon': 'leaf'})
            if protein > 10:
                health_indicators.append({'type': 'positive', 'label': 'High Protein', 'icon': 'dumbbell'})
            if sodium > 400:
                health_indicators.append({'type': 'warning', 'label': 'High Sodium', 'icon': 'exclamation'})
            if sugars > 15:
                health_indicators.append({'type': 'warning', 'label': 'High Sugar', 'icon': 'exclamation'})
            if (product.processed_level or 3) >= 4:
                health_indicators.append({'type': 'negative', 'label': 'Ultra Processed', 'icon': 'times'})
            if health_score < 40:
                health_indicators.append({'type': 'negative', 'label': 'Low Nutritional Value', 'icon': 'times'})
            
            # Determine processing level text
            processed_levels = [
                'Minimally Processed',
                'Lightly Processed', 
                'Moderately Processed',
                'Highly Processed',
                'Ultra Processed'
            ]
            processed_level_text = processed_levels[(product.processed_level or 3) - 1]
            product_payload = product.to_dict()
            product_payload['processed_level_text'] = processed_level_text
            product_payload['health_indicators'] = health_indicators
            product_payload['healthier_alternatives_detailed'] = resolve_healthier_alternatives(
                product_payload.get('healthier_alternatives')
            )
            
            return jsonify({
                'success': True,
                'source': 'admin_catalog',
                'strict_mode': True,
                'product': product_payload,
                'alternatives': [alt.__dict__ for alt in alternatives]
            })
        
        scan_record.success = False
        scan_record.error_message = 'Product not found in admin catalog'
        db.session.add(scan_record)
        db.session.commit()
        
        return jsonify({
            'success': False,
            'message': 'Product not found in admin catalog. Please ask admin to add this product.',
            'barcode': barcode,
            'source': 'admin_catalog',
            'strict_mode': True
        })
    
    except SQLAlchemyError as e:
        db.session.rollback()
        app.logger.error(f"Database error scanning barcode: {str(e)}")
        return jsonify({'message': 'Failed to scan barcode', 'error': str(e)}), 500

@app.route('/api/admin/users/<int:user_id>/inventory', methods=['GET'])
@jwt_required()
@admin_required
def admin_get_user_inventory(user_id):
    """Admin gets specific user's inventory"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'message': 'User not found'}), 404
        
        items = InventoryItem.query.filter_by(
            user_id=user_id,
            is_active=True
        ).order_by(desc(InventoryItem.updated_at)).all()
        
        # Get user's alerts
        alerts = InventoryAlert.query.filter_by(
            user_id=user_id,
            is_resolved=False
        ).order_by(desc(InventoryAlert.created_at)).all()
        
        return jsonify({
            'user': {'id': user.id, 'username': user.username, 'email': user.email},
            'inventory_items': [item.to_dict() for item in items],
            'alerts': [alert.to_dict() for alert in alerts],
            'low_stock_count': sum(1 for i in items if i.quantity <= i.min_threshold),
            'expiring_count': sum(1 for i in items if i.expiry_date and (i.expiry_date - datetime.now().date()).days <= 3)
        })
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error getting user inventory: {str(e)}")
        return jsonify({'message': 'Failed to retrieve user inventory'}), 500

# API Routes - Barcode Scanning
@app.route('/api/scan-barcode', methods=['POST'])
@jwt_required()
def scan_barcode():
    """Scan barcode and return product information"""
    user_id = int(int(get_jwt_identity()))
    
    try:
        data = request.get_json()
        
        if not data or 'barcode' not in data:
            return jsonify({'message': 'Barcode is required'}), 400
        
        barcode = normalize_barcode(data.get('barcode'))
        
        # Validate barcode format (must be numeric and reasonable length)
        if not barcode or len(barcode.strip()) < 3:
            return jsonify({
                'success': False,
                'message': 'Invalid barcode format. Barcode must contain only numbers',
                'barcode': barcode
            }), 400
        
        if len(barcode) < 8 or len(barcode) > 18:
            return jsonify({
                'success': False,
                'message': 'Invalid barcode length. Standard barcodes are 8-18 digits',
                'barcode': barcode
            }), 400
        scan_type = data.get('scan_type', 'product_lookup')
        
        # Log the scan
        scan_record = BarcodeScan(
            user_id=user_id,
            barcode=barcode,
            scan_type=scan_type
        )
        
        # Find product by barcode
        product, barcode = find_admin_product_by_barcode(barcode)
        if product:
            scan_record.product_id = product.id
            scan_record.success = True
            
            db.session.add(scan_record)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'product': product.to_dict(),
                'source': 'admin_catalog',
                'strict_mode': True,
                'alternatives': [alt.to_dict() for alt in generate_alternative_products(product, 3)]
            })

        scan_record.success = False
        scan_record.error_message = 'Product not found in admin catalog'
        db.session.add(scan_record)
        db.session.commit()
        
        return jsonify({
            'success': False,
            'message': 'Product not found in admin catalog. Please ask admin to add this product.',
            'barcode': barcode,
            'source': 'admin_catalog',
            'strict_mode': True
        })
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error scanning barcode: {str(e)}")
        db.session.rollback()
        return jsonify({'message': 'Failed to scan barcode'}), 500

@app.route('/api/admin/add-product-barcode', methods=['POST'])
@jwt_required()
@admin_required
def admin_add_product_barcode():
    """Admin adds product using barcode scan"""
    try:
        data = request.get_json()
        
        required_fields = ['barcode', 'name', 'category']
        for field in required_fields:
            if field not in data:
                return jsonify({'message': f'Missing required field: {field}'}), 400
        
        normalized_barcode = normalize_barcode(data.get('barcode'))
        if not normalized_barcode:
            return jsonify({'message': 'Barcode is required'}), 400

        # Check if barcode already exists
        existing_product, _ = find_product_by_barcode(normalized_barcode)
        if existing_product and existing_product.data_source in ADMIN_PRODUCT_SOURCES:
            return jsonify({'message': 'Product with this barcode already exists'}), 409
        
        # Create new product or promote existing non-admin record into admin catalog
        product = existing_product if existing_product else FoodProduct()
        product.barcode = normalized_barcode
        product.name = data['name']
        product.brand = data.get('brand', '')
        product.category = data['category']
        product.ingredients = data.get('ingredients', '')
        product.nutrition_info = json.dumps(data.get('nutrition_info', {}))
        product.health_score = data.get('health_score', 50)
        product.processed_level = data.get('processed_level', 2)
        product.price = data.get('price', 0)
        product.image_url = data.get('image_url', '')
        product.serving_size = data.get('serving_size', '100')
        product.serving_size_unit = data.get('serving_size_unit', 'g')
        product.data_source = 'admin_barcode_scan'
        product.last_updated = datetime.utcnow()
        product.updated_at = datetime.utcnow()

        if not existing_product:
            db.session.add(product)
        db.session.commit()
        
        # Log the scan
        scan_record = BarcodeScan(
            user_id=int(get_jwt_identity()),
            barcode=normalized_barcode,
            product_id=product.id,
            scan_type='admin_add',
            success=True
        )
        db.session.add(scan_record)
        db.session.commit()
        
        return jsonify({
            'message': 'Product saved to admin catalog successfully',
            'product': product.to_dict()
        }), 201
    
    except SQLAlchemyError as e:
        app.logger.error(f"Database error adding product: {str(e)}")
        db.session.rollback()
        return jsonify({'message': 'Failed to add product'}), 500

# API Routes - Discount Management
@app.route('/api/admin/discounts', methods=['GET', 'POST'])
@jwt_required()
@admin_required
def admin_discounts():
    """Admin list/create discounts"""
    if request.method == 'GET':
        try:
            discounts = Discount.query.order_by(desc(Discount.created_at)).all()
            return jsonify({
                'discounts': [d.to_dict() for d in discounts]
            })
        except SQLAlchemyError as e:
            app.logger.error(f"Database error getting discounts: {str(e)}")
            return jsonify({'message': 'Failed to retrieve discounts'}), 500
    
    # POST - Create new discount
    data = request.get_json()
    try:
        if not data.get('title') or not data.get('code'):
            return jsonify({'message': 'Title and code are required'}), 400
        
        # Check if code already exists
        if Discount.query.filter_by(code=data['code'].upper()).first():
            return jsonify({'message': 'Discount code already exists'}), 409
        
        discount = Discount(
            title=data['title'],
            description=data.get('description', ''),
            code=data['code'].upper(),
            discount_type=data.get('discount_type', 'percentage'),
            discount_value=data.get('discount_value', 0),
            min_amount=data.get('min_amount', 0),
            max_discount=data.get('max_discount', 0),
            applicable_items=data.get('applicable_items', 'all'),
            start_date=datetime.fromisoformat(data['start_date']) if data.get('start_date') else None,
            expiry_date=datetime.fromisoformat(data['expiry_date']) if data.get('expiry_date') else None,
            is_active=data.get('is_active', True),
            max_usage=data.get('max_usage', 0),
            created_by=int(get_jwt_identity())
        )
        
        db.session.add(discount)
        db.session.commit()
        
        return jsonify({
            'message': 'Discount created successfully',
            'discount': discount.to_dict()
        }), 201
    
    except ValueError as e:
        return jsonify({'message': f'Invalid data: {str(e)}'}), 400
    except SQLAlchemyError as e:
        db.session.rollback()
        app.logger.error(f"Database error creating discount: {str(e)}")
        return jsonify({'message': 'Failed to create discount'}), 500


@app.route('/api/admin/discounts/<int:discount_id>', methods=['PUT', 'DELETE'])
@jwt_required()
@admin_required
def admin_discount_detail(discount_id):
    """Admin update/delete discount"""
    discount = Discount.query.get(discount_id)
    if not discount:
        return jsonify({'message': 'Discount not found'}), 404
    
    if request.method == 'PUT':
        data = request.get_json()
        try:
            if 'title' in data:
                discount.title = data['title']
            if 'description' in data:
                discount.description = data['description']
            if 'discount_type' in data:
                discount.discount_type = data['discount_type']
            if 'discount_value' in data:
                discount.discount_value = data['discount_value']
            if 'min_amount' in data:
                discount.min_amount = data['min_amount']
            if 'max_discount' in data:
                discount.max_discount = data['max_discount']
            if 'applicable_items' in data:
                discount.applicable_items = data['applicable_items']
            if 'start_date' in data:
                discount.start_date = datetime.fromisoformat(data['start_date']) if data['start_date'] else None
            if 'expiry_date' in data:
                discount.expiry_date = datetime.fromisoformat(data['expiry_date']) if data['expiry_date'] else None
            if 'is_active' in data:
                discount.is_active = data['is_active']
            
            db.session.commit()
            return jsonify({
                'message': 'Discount updated successfully',
                'discount': discount.to_dict()
            })
        except ValueError as e:
            return jsonify({'message': f'Invalid data: {str(e)}'}), 400
        except SQLAlchemyError as e:
            db.session.rollback()
            return jsonify({'message': 'Failed to update discount'}), 500
    
    elif request.method == 'DELETE':
        try:
            db.session.delete(discount)
            db.session.commit()
            return jsonify({'message': 'Discount deleted successfully'})
        except SQLAlchemyError as e:
            db.session.rollback()
            return jsonify({'message': 'Failed to delete discount'}), 500


@app.route('/api/discounts', methods=['GET'])
@jwt_required()
def user_discounts():
    """Get active discounts available to users"""
    try:
        now = datetime.utcnow()
        discounts = Discount.query.filter(
            Discount.is_active == True,
            (Discount.start_date == None) | (Discount.start_date <= now),
            (Discount.expiry_date == None) | (Discount.expiry_date >= now)
        ).order_by(desc(Discount.created_at)).all()
        
        return jsonify({
            'discounts': [d.to_dict() for d in discounts]
        })
    except SQLAlchemyError as e:
        app.logger.error(f"Database error getting user discounts: {str(e)}")
        return jsonify({'message': 'Failed to retrieve discounts'}), 500


@app.route('/api/discounts/validate', methods=['POST'])
@jwt_required()
def validate_discount():
    """Validate and apply a discount code"""
    user_id = int(int(get_jwt_identity()))
    data = request.get_json()
    
    if not data or not data.get('code') or not data.get('subtotal'):
        return jsonify({'message': 'Code and subtotal are required'}), 400
    
    discount = Discount.query.filter_by(code=data['code'].upper(), is_active=True).first()
    
    if not discount:
        return jsonify({'message': 'Invalid discount code', 'valid': False}), 404
    
    if not discount.is_valid():
        return jsonify({'message': 'This discount code has expired or is no longer valid', 'valid': False}), 400
    
    subtotal = float(data['subtotal'])
    discount_amount = discount.calculate_discount(subtotal)
    
    if discount_amount <= 0:
        return jsonify({'message': 'This discount cannot be applied to your order', 'valid': False}), 400
    
    return jsonify({
        'valid': True,
        'discount': discount.to_dict(),
        'discount_amount': discount_amount,
        'new_total': round(subtotal - discount_amount, 2)
    })


# Initialize Database
@app.before_request
def create_tables():
    """Create database tables and initial data"""
    db.create_all()
    
    # Check if admin user exists
    if not User.query.filter_by(is_admin=True).first():
        # Create default admin user
        admin = User(
            username='admin',
            email='admin@healthymeal.com',
            is_admin=True,
            is_verified=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
        
        # Create sample health quotes
        quotes = [
            {"quote": "Let food be thy medicine and medicine be thy food.", "author": "Hippocrates"},
            {"quote": "To eat is a necessity, but to eat intelligently is an art.", "author": "La Rochefoucauld"},
            {"quote": "He who has health has hope; and he who has hope has everything.", "author": "Arabian Proverb"},
            {"quote": "Take care of your body. It's the only place you have to live.", "author": "Jim Rohn"},
            {"quote": "A healthy outside starts from the inside.", "author": "Robert Urich"},
            {"quote": "Health is a state of complete harmony of the body, mind and spirit.", "author": "B.K.S. Iyengar"},
            {"quote": "A good laugh and a long sleep are the best cures in the doctor's book.", "author": "Irish Proverb"},
            {"quote": "The first wealth is health.", "author": "Ralph Waldo Emerson"}
        ]
        
        for quote_data in quotes:
            quote = HealthQuote(
                quote=quote_data["quote"],
                author=quote_data["author"]
            )
            db.session.add(quote)
        
        # Create sample city price multipliers
        cities = [
            {"state": "Maharashtra", "city": "Mumbai", "multiplier": 1.2},
            {"state": "Maharashtra", "city": "Pune", "multiplier": 1.0},
            {"state": "Maharashtra", "city": "Nagpur", "multiplier": 0.9},
            {"state": "Delhi", "city": "New Delhi", "multiplier": 1.15},
            {"state": "Karnataka", "city": "Bangalore", "multiplier": 1.1},
            {"state": "West Bengal", "city": "Kolkata", "multiplier": 0.9},
            {"state": "Tamil Nadu", "city": "Chennai", "multiplier": 0.95},
            {"state": "Uttar Pradesh", "city": "Lucknow", "multiplier": 0.85},
            {"state": "Gujarat", "city": "Ahmedabad", "multiplier": 0.9},
            {"state": "Rajasthan", "city": "Jaipur", "multiplier": 0.85}
        ]
        
        for city_data in cities:
            city_price = CityPriceMultiplier(
                state=city_data["state"],
                city=city_data["city"],
                multiplier=city_data["multiplier"]
            )
            db.session.add(city_price)
        
        # Create sample recipes
        create_sample_recipes()
        
        # Create sample products
        create_sample_products()
        
        # Create system settings
        set_system_setting('app_name', 'HealthyMeal')
        set_system_setting('app_version', '1.0.0')
        set_system_setting('maintenance_mode', 'false')
        set_system_setting('enable_registration', 'true')
        set_system_setting('max_meal_plan_days', '28')
        
        db.session.commit()
        app.logger.info('Database initialized with default admin user and sample data')

# Serve Frontend
@app.route('/')
def index():
    """Serve the main application"""
    return render_template('index.html')

@app.route('/static/<path:filename>')
def static_files(filename):
    """Serve static files"""
    return send_from_directory('static', filename)

# Error Handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'message': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'message': 'Internal server error'}), 500

@app.errorhandler(401)
def unauthorized(error):
    return jsonify({'message': 'Unauthorized access'}), 401

@app.errorhandler(403)
def forbidden(error):
    return jsonify({'message': 'Access forbidden'}), 403

# Celery Tasks
if celery_app:
    @celery_app.task
    def send_email_notification(user_id, subject, message):
        """Send email notification to user"""
        user = User.query.get(user_id)
        if user:
            app.logger.info(f"Email to {user.email}: {subject} - {message}")
            
            # Create in-app notification
            create_notification(user_id, subject, message, 'info')

    @celery_app.task
    def generate_weekly_meal_plans():
        """Generate weekly meal plans for all verified users"""
        users = User.query.filter_by(is_verified=True).all()
        
        for user in users:
            if user.profile:
                app.logger.info(f"Generating meal plan for user {user.username}")
                
                # Create notification
                create_notification(
                    user.id,
                    'Weekly Meal Plan Available',
                    'Your personalized weekly meal plan is ready to view.'
                )

    @celery_app.task
    def update_usda_products():
        """Update products from USDA database"""
        app.logger.info("Running USDA product update task")
        
        # Get all products with FDC ID
        usda_products = FoodProduct.query.filter(
            FoodProduct.fdc_id.isnot(None)
        ).all()
        
        for product in usda_products:
            try:
                # Get updated data from USDA
                usda_food = usda_client.get_food_details(product.fdc_id)
                
                if usda_food:
                    # Process and update product
                    processed_food = usda_client.process_usda_food(usda_food)
                    
                    if processed_food:
                        product.name = processed_food['name']
                        product.brand = processed_food['brand']
                        product.category = processed_food['category']
                        product.ingredients = processed_food['ingredients']
                        product.nutrition_info = json.dumps(processed_food['nutrition_info'])
                        product.health_score = processed_food['health_score']
                        product.processed_level = processed_food['processed_level']
                        product.serving_size = processed_food['serving_size']
                        product.serving_size_unit = processed_food['serving_size_unit']
                        product.last_updated = datetime.utcnow()
                        
                        db.session.commit()
                        app.logger.info(f"Updated product {product.name} from USDA")
            except Exception as e:
                app.logger.error(f"Error updating product {product.id}: {str(e)}")

    # Schedule periodic tasks
    @celery_app.on_after_configure.connect
    def setup_periodic_tasks(sender, **kwargs):
        # Generate weekly meal plans every Sunday at 8 AM
        sender.add_periodic_task(
            crontab(hour=8, day_of_week=6),
            generate_weekly_meal_plans.s(),
            name='generate-weekly-meal-plans'
        )
        
        # Update USDA products every day at 2 AM
        sender.add_periodic_task(
            crontab(hour=2, minute=0),
            update_usda_products.s(),
            name='update-usda-products'
        )

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
