
        function healthyMealApp() {
            return {
                // App State
                loading: false,
                darkMode: false,
                isLoggedIn: false,
                user: null,
                userRole: null, // 'user' or 'admin'
                token: null,
                userMenuOpen: false,
                currentSection: 'home', // Current active section
                
                // Modals
                showLoginModal: false,
                showRegisterModal: false,
                showAddProductModal: false,
                showAddRecipeModal: false,
                showAddUserModal: false,
                showViewProductModal: false,
                showViewRecipeModal: false,
                showViewUserModal: false,
                showViewMealPlanModal: false,
                showViewShoppingListModal: false,
                showIngredientModal: false,
                showAddDiscountModal: false,
                showInventoryModal: false,
                
                // Forms
                loginForm: {
                    username: '',
                    password: '',
                    role: 'user'
                },
                loginError: '',
                registerForm: {
                    firstName: '',
                    lastName: '',
                    username: '',
                    email: '',
                    phone: '',
                    dateOfBirth: '',
                    gender: '',
                    height: '',
                    weight: '',
                    activityLevel: '',
                    healthGoal: '',
                    dietaryPreference: '',
                    allergies: '',
                    password: '',
                    confirmPassword: ''
                },
                contactForm: {
                    name: '',
                    email: '',
                    subject: '',
                    message: ''
                },
                mealPlanForm: {
                    duration: 7,
                    familySize: 1,
                    budgetOverride: false,
                    weeklyBudget: 2000
                },
                nutritionLogForm: {
                    date: new Date().toISOString().split('T')[0],
                    calories: 0,
                    protein: 0,
                    carbs: 0,
                    fat: 0,
                    waterIntake: 0,
                    notes: ''
                },
                productForm: {
                    name: '',
                    brand: '',
                    category: '',
                    sub_category: '',
                    barcode: '',
                    price: 0,
                    quantity: 0,
                    unit: 'g',
                    serving_size: '100',
                    serving_size_unit: 'g',
                    description: '',
                    nutritionInfo: {
                        calories: 0,
                        protein: 0,
                        carbs: 0,
                        fat: 0,
                        sugar: 0,
                        fiber: 0,
                        sodium: 0
                    },
                    ingredients: [],
                    allergens: [],
                    health_tags: [],
                    processed_level: 1,
                    health_insights: [],
                    shelf_life: '',
                    healthier_alternatives: [],
                    image_url: ''
                },
                recipeForm: {
                    name: '',
                    description: '',
                    image_url: '',
                    prepTime: 0,
                    cookTime: 0,
                    servings: 1,
                    difficulty: 'medium',
                    cuisine: 'Indian',
                    mealType: 'lunch',
                    dietType: 'veg',
                    cost: 0,
                    ingredients: [],
                    instructions: [],
                    nutritionInfo: {
                        calories: 0,
                        protein: 0,
                        carbs: 0,
                        fat: 0
                    }
                },
                userForm: {
                    username: '',
                    email: '',
                    password: '',
                    role: 'user',
                    isVerified: false
                },
                ingredientForm: {
                    ingredients: []
                },
                discountForm: {
                    title: '',
                    description: '',
                    code: '',
                    percentage: 0,
                    minAmount: 0,
                    maxDiscount: 0,
                    maxUsage: 0,
                    startDate: '',
                    expiryDate: '',
                    applicableItems: 'all',
                    specificItems: '',
                    isActive: true
                },
                inventoryForm: {
                    product_id: '',
                    quantity: 0,
                    unit: 'pieces',
                    min_threshold: 1,
                    expiry_date: '',
                    location: '',
                    notes: ''
                },
                
                // Editing States
                editingProduct: false,
                editingRecipe: false,
                editingUser: false,
                editingDiscount: false,
                editingInventoryItem: false,
                editingProductId: null,
                editingRecipeId: null,
                editingUserId: null,
                editingDiscountId: null,
                
                // Viewing States
                viewingProduct: {},
                viewingRecipe: {},
                viewingUser: {},
                viewingMealPlan: {},
                viewingShoppingList: {},
                
                // Filters
                mealPlanFilters: [],
                recommendationFilter: 'all',
                
                // Loading states
                loginLoading: false,
                registerLoading: false,
                mealPlanGenerating: false,
                savingNutritionLog: false,
                addProductLoading: false,
                addRecipeLoading: false,
                addUserLoading: false,
                addDiscountLoading: false,
                inventoryLoading: false,
                
                // Data
                mealPlans: [],
                shoppingLists: [],
                nutritionLogs: [],
                nutritionAverages: {},
                recommendations: {
                    recipes: [],
                    products: []
                },
                adminStats: {},
                adminUsers: [],
                adminRecipes: [],
                adminProducts: [],
                adminRecentActivities: [],
                filteredAdminProducts: [],
                filteredAdminUsers: [],
                products: [],
                inventoryItems: [],
                inventoryAlerts: [],
                userMealPlans: [],
                selectedMealPlanUser: '',
                viewingMealPlanIngredients: null,
                
                // Inventory Management
                adminInventoryTab: 'users',
                adminInventoryUsers: [],
                selectedUserInventory: { user: null, inventory_items: [], alerts: [], meal_plans: [], low_stock_count: 0, expiring_count: 0 },
                adminInventoryForm: {
                    user_id: '',
                    product_id: '',
                    quantity: 0,
                    unit: 'pieces',
                    min_threshold: 1,
                    expiry_date: '',
                    location: '',
                    notes: ''
                },
                barcodeScanner: {
                    barcode: '',
                    result: null,
                    loading: false,
                    nutritionChart: null,
                    healthChart: null
                },
                lastGeneratedMealPlanId: null,
                myInventoryItems: [],
                unreadAlertCount: 0,
                healthQuotes: [],
                currentQuoteIndex: 0,
                quoteRotationTimer: null,
                alertForm: {
                    alert_type: '',
                    message: '',
                    send_to: 'all',
                    user_id: ''
                },
                sendingAlert: false,
                
                // Search
                adminUsersSearch: '',
                adminProductsSearch: '',
                
                // Dashboard
                todayCalories: 0,
                todayWater: 0,
                activeMealPlans: 0,
                recentActivities: [],
                
                // Shopping List
                appliedDiscount: null,
                availableDiscounts: [],
                discounts: [],
                
                // Notification
                notification: {
                    show: false,
                    type: 'info',
                    title: '',
                    message: ''
                },
                
                // Charts
                macrosChart: null,
                caloriesChart: null,
                
                // Predefined admin usernames for demo
                adminUsernames: ['admin', 'administrator', 'superadmin'],
                
                // Recipe and Product Data
                recipeDatabase: [
                    // Vegetarian Recipes
                    { id: 1, name: 'Palak Paneer', cuisine: 'Indian', meal_type: 'dinner', diet_type: 'veg', prep_time: 15, cook_time: 20, cost: 40, nutrition_info: { calories: 280, protein: 15, carbs: 10, fat: 18 }, ingredients: [{name: 'Spinach', quantity: '200g'}, {name: 'Paneer', quantity: '200g'}, {name: 'Onion', quantity: '1 medium'}, {name: 'Tomato', quantity: '2 medium'}, {name: 'Ginger-Garlic Paste', quantity: '2 tbsp'}, {name: 'Spices', quantity: 'As required'}], instructions: ['Wash and chop spinach leaves', 'Cube paneer and lightly fry', 'Prepare gravy with onions, tomatoes, and spices', 'Add spinach and cook until wilted', 'Add paneer and simmer for 10 minutes'] },
                    { id: 2, name: 'Vegetable Biryani', cuisine: 'Indian', meal_type: 'lunch', diet_type: 'veg', prep_time: 20, cook_time: 30, cost: 50, nutrition_info: { calories: 320, protein: 8, carbs: 45, fat: 12 }, ingredients: [{name: 'Basmati Rice', quantity: '1 cup'}, {name: 'Mixed Vegetables', quantity: '2 cups'}, {name: 'Yogurt', quantity: '1/2 cup'}, {name: 'Biryani Masala', quantity: '2 tbsp'}, {name: 'Onion', quantity: '2 medium'}, {name: 'Ghee', quantity: '3 tbsp'}], instructions: ['Soak rice for 30 minutes', 'Sauté onions until golden', 'Add vegetables and cook for 5 minutes', 'Add yogurt and biryani masala', 'Layer rice and vegetables, cook on dum for 20 minutes'] },
                    { id: 3, name: 'Mushroom Risotto', cuisine: 'Italian', meal_type: 'dinner', diet_type: 'veg', prep_time: 10, cook_time: 25, cost: 60, nutrition_info: { calories: 350, protein: 12, carbs: 50, fat: 10 }, ingredients: [{name: 'Arborio Rice', quantity: '1 cup'}, {name: 'Mushrooms', quantity: '200g'}, {name: 'White Wine', quantity: '1/4 cup'}, {name: 'Vegetable Broth', quantity: '3 cups'}, {name: 'Parmesan Cheese', quantity: '1/2 cup'}, {name: 'Butter', quantity: '2 tbsp'}], instructions: ['Sauté mushrooms until golden', 'Add rice and toast for 2 minutes', 'Add wine and stir until absorbed', 'Add broth one ladle at a time, stirring constantly', 'Finish with butter and parmesan'] },
                    { id: 4, name: 'Greek Salad', cuisine: 'Mediterranean', meal_type: 'lunch', diet_type: 'veg', prep_time: 15, cook_time: 0, cost: 35, nutrition_info: { calories: 220, protein: 6, carbs: 15, fat: 15 }, ingredients: [{name: 'Cucumber', quantity: '1 large'}, {name: 'Tomatoes', quantity: '2 medium'}, {name: 'Red Onion', quantity: '1/2'}, {name: 'Feta Cheese', quantity: '100g'}, {name: 'Olives', quantity: '1/2 cup'}, {name: 'Olive Oil', quantity: '2 tbsp'}], instructions: ['Chop cucumber, tomatoes, and onion', 'Combine vegetables in a bowl', 'Add olives and crumbled feta', 'Drizzle with olive oil and lemon juice', 'Toss well and serve'] },
                    { id: 5, name: 'Tofu Stir Fry', cuisine: 'Asian', meal_type: 'dinner', diet_type: 'veg', prep_time: 10, cook_time: 15, cost: 45, nutrition_info: { calories: 260, protein: 18, carbs: 20, fat: 10 }, ingredients: [{name: 'Tofu', quantity: '200g'}, {name: 'Mixed Vegetables', quantity: '2 cups'}, {name: 'Soy Sauce', quantity: '2 tbsp'}, {name: 'Ginger', quantity: '1 inch piece'}, {name: 'Garlic', quantity: '3 cloves'}, {name: 'Sesame Oil', quantity: '1 tbsp'}], instructions: ['Press tofu to remove excess water', 'Cut tofu into cubes and pan-fry until golden', 'Stir-fry vegetables for 3-4 minutes', 'Add tofu and sauce', 'Toss everything together and serve'] },
                    
                    // Non-Vegetarian Recipes
                    { id: 6, name: 'Chicken Tikka', cuisine: 'Indian', meal_type: 'dinner', diet_type: 'non_veg', prep_time: 30, cook_time: 20, cost: 75, nutrition_info: { calories: 380, protein: 35, carbs: 10, fat: 22 }, ingredients: [{name: 'Chicken Breast', quantity: '500g'}, {name: 'Yogurt', quantity: '1 cup'}, {name: 'Tikka Masala', quantity: '2 tbsp'}, {name: 'Lemon Juice', quantity: '2 tbsp'}, {name: 'Ginger-Garlic Paste', quantity: '2 tbsp'}, {name: 'Onion', quantity: '1 medium'}], instructions: ['Cut chicken into cubes', 'Marinate chicken in yogurt and spices for 30 minutes', 'Thread chicken onto skewers', 'Grill or bake for 15-20 minutes', 'Serve with mint chutney'] },
                    { id: 7, name: 'Grilled Salmon', cuisine: 'Continental', meal_type: 'dinner', diet_type: 'non_veg', prep_time: 10, cook_time: 15, cost: 90, nutrition_info: { calories: 420, protein: 40, carbs: 5, fat: 25 }, ingredients: [{name: 'Salmon Fillet', quantity: '300g'}, {name: 'Lemon', quantity: '1'}, {name: 'Olive Oil', quantity: '1 tbsp'}, {name: 'Dill', quantity: '1 tbsp'}, {name: 'Garlic', quantity: '2 cloves'}, {name: 'Salt and Pepper', quantity: 'To taste'}], instructions: ['Season salmon with salt, pepper, and garlic', 'Drizzle with olive oil and lemon juice', 'Grill for 6-8 minutes per side', 'Garnish with fresh dill', 'Serve with lemon wedges'] },
                    { id: 8, name: 'Chicken Biryani', cuisine: 'Indian', meal_type: 'lunch', diet_type: 'non_veg', prep_time: 20, cook_time: 30, cost: 70, nutrition_info: { calories: 450, protein: 30, carbs: 40, fat: 18 }, ingredients: [{name: 'Basmati Rice', quantity: '1 cup'}, {name: 'Chicken', quantity: '300g'}, {name: 'Yogurt', quantity: '1/2 cup'}, {name: 'Biryani Masala', quantity: '2 tbsp'}, {name: 'Onion', quantity: '2 medium'}, {name: 'Saffron Milk', quantity: '1/4 cup'}], instructions: ['Marinate chicken for 30 minutes', 'Soak rice for 30 minutes', 'Sauté onions until golden', 'Cook chicken with spices until done', 'Layer rice and chicken, cook on dum for 20 minutes'] },
                    { id: 9, name: 'Beef Stir Fry', cuisine: 'Asian', meal_type: 'dinner', diet_type: 'non_veg', prep_time: 15, cook_time: 10, cost: 80, nutrition_info: { calories: 400, protein: 32, carbs: 15, fat: 22 }, ingredients: [{name: 'Beef Strips', quantity: '250g'}, {name: 'Mixed Vegetables', quantity: '2 cups'}, {name: 'Soy Sauce', quantity: '2 tbsp'}, {name: 'Ginger', quantity: '1 inch piece'}, {name: 'Garlic', quantity: '3 cloves'}, {name: 'Sesame Oil', quantity: '1 tbsp'}], instructions: ['Marinate beef in soy sauce and cornstarch', 'Stir-fry beef until browned', 'Add vegetables and stir-fry for 3-4 minutes', 'Add sauce and toss everything together', 'Serve over rice'] },
                    { id: 10, name: 'Fish Curry', cuisine: 'Indian', meal_type: 'lunch', diet_type: 'non_veg', prep_time: 15, cook_time: 25, cost: 75, nutrition_info: { calories: 380, protein: 28, carbs: 20, fat: 20 }, ingredients: [{name: 'Fish Fillets', quantity: '300g'}, {name: 'Coconut Milk', quantity: '1 cup'}, {name: 'Curry Paste', quantity: '2 tbsp'}, {name: 'Tamarind Pulp', quantity: '2 tbsp'}, {name: 'Curry Leaves', quantity: '1 sprig'}, {name: 'Mustard Seeds', quantity: '1 tsp'}], instructions: ['Marinate fish with salt and turmeric', 'Heat oil and splutter mustard seeds', 'Add curry paste and sauté for 2 minutes', 'Add coconut milk and tamarind pulp', 'Simmer and add fish, cook for 10 minutes'] },
                    
                    // Eggetarian Recipes
                    { id: 11, name: 'Egg Curry', cuisine: 'Indian', meal_type: 'dinner', diet_type: 'eggetarian', prep_time: 10, cook_time: 20, cost: 35, nutrition_info: { calories: 280, protein: 18, carbs: 8, fat: 18 }, ingredients: [{name: 'Eggs', quantity: '4'}, {name: 'Onion', quantity: '2 medium'}, {name: 'Tomato', quantity: '2 medium'}, {name: 'Ginger-Garlic Paste', quantity: '1 tbsp'}, {name: 'Curry Powder', quantity: '1 tbsp'}, {name: 'Coconut Milk', quantity: '1/2 cup'}], instructions: ['Hard boil eggs and cut in half', 'Sauté onions until golden', 'Add tomatoes and ginger-garlic paste', 'Add spices and cook for 2 minutes', 'Add coconut milk and eggs, simmer for 10 minutes'] },
                    { id: 12, name: 'Spanish Omelette', cuisine: 'Continental', meal_type: 'breakfast', diet_type: 'eggetarian', prep_time: 5, cook_time: 10, cost: 25, nutrition_info: { calories: 250, protein: 15, carbs: 10, fat: 16 }, ingredients: [{name: 'Eggs', quantity: '3'}, {name: 'Potato', quantity: '1 medium'}, {name: 'Onion', quantity: '1/2'}, {name: 'Bell Pepper', quantity: '1/4'}, {name: 'Olive Oil', quantity: '1 tbsp'}, {name: 'Cheese', quantity: '2 tbsp'}], instructions: ['Thinly slice potato and pan-fry until tender', 'Sauté onion and bell pepper', 'Beat eggs with salt and pepper', 'Add vegetables to eggs', 'Cook omelette until set, sprinkle with cheese'] },
                    { id: 13, name: 'Egg Fried Rice', cuisine: 'Asian', meal_type: 'lunch', diet_type: 'eggetarian', prep_time: 10, cook_time: 15, cost: 30, nutrition_info: { calories: 320, protein: 12, carbs: 40, fat: 12 }, ingredients: [{name: 'Cooked Rice', quantity: '2 cups'}, {name: 'Eggs', quantity: '2'}, {name: 'Mixed Vegetables', quantity: '1 cup'}, {name: 'Soy Sauce', quantity: '2 tbsp'}, {name: 'Spring Onions', quantity: '2'}, {name: 'Sesame Oil', quantity: '1 tsp'}], instructions: ['Heat oil in a wok', 'Scramble eggs and set aside', 'Stir-fry vegetables for 2-3 minutes', 'Add rice and soy sauce', 'Add eggs and spring onions, toss well'] },
                    { id: 14, name: 'Shakshuka', cuisine: 'Mediterranean', meal_type: 'breakfast', diet_type: 'eggetarian', prep_time: 5, cook_time: 15, cost: 30, nutrition_info: { calories: 280, protein: 14, carbs: 12, fat: 18 }, ingredients: [{name: 'Eggs', quantity: '3'}, {name: 'Tomatoes', quantity: '4 medium'}, {name: 'Bell Pepper', quantity: '1'}, {name: 'Onion', quantity: '1 medium'}, {name: 'Feta Cheese', quantity: '50g'}, {name: 'Harissa', quantity: '1 tbsp'}], instructions: ['Sauté onions and peppers until soft', 'Add tomatoes and harissa, simmer for 10 minutes', 'Make wells in the sauce and crack eggs into them', 'Cover and cook until eggs are set', 'Sprinkle with feta cheese and serve'] },
                    { id: 15, name: 'Egg Bhurji', cuisine: 'Indian', meal_type: 'breakfast', diet_type: 'eggetarian', prep_time: 5, cook_time: 10, cost: 20, nutrition_info: { calories: 240, protein: 16, carbs: 5, fat: 16 }, ingredients: [{name: 'Eggs', quantity: '3'}, {name: 'Onion', quantity: '1 medium'}, {name: 'Tomato', quantity: '1 medium'}, {name: 'Green Chilies', quantity: '2'}, {name: 'Turmeric Powder', quantity: '1/2 tsp'}, {name: 'Fresh Coriander', quantity: '2 tbsp'}], instructions: ['Chop onions, tomatoes, and chilies', 'Sauté onions until golden', 'Add tomatoes and chilies, cook until soft', 'Add turmeric and salt', 'Add beaten eggs and scramble until cooked'] },
                    
                    // Heart-Friendly Recipes
                    { id: 16, name: 'Quinoa Salad', cuisine: 'Mediterranean', meal_type: 'lunch', diet_type: 'heart_friendly', prep_time: 15, cook_time: 0, cost: 45, nutrition_info: { calories: 290, protein: 10, carbs: 35, fat: 12 }, ingredients: [{name: 'Quinoa', quantity: '1 cup cooked'}, {name: 'Cherry Tomatoes', quantity: '1 cup'}, {name: 'Cucumber', quantity: '1 medium'}, {name: 'Feta Cheese', quantity: '50g'}, {name: 'Olives', quantity: '1/4 cup'}, {name: 'Lemon Vinaigrette', quantity: '2 tbsp'}], instructions: ['Cook quinoa and let cool', 'Chop tomatoes and cucumber', 'Combine quinoa with vegetables', 'Add olives and crumbled feta', 'Drizzle with lemon vinaigrette'] },
                    { id: 17, name: 'Grilled Fish with Vegetables', cuisine: 'Continental', meal_type: 'dinner', diet_type: 'heart_friendly', prep_time: 15, cook_time: 20, cost: 70, nutrition_info: { calories: 340, protein: 35, carbs: 10, fat: 15 }, ingredients: [{name: 'Fish Fillet', quantity: '200g'}, {name: 'Mixed Vegetables', quantity: '2 cups'}, {name: 'Olive Oil', quantity: '1 tbsp'}, {name: 'Lemon', quantity: '1/2'}, {name: 'Herbs', quantity: '1 tbsp'}, {name: 'Garlic', quantity: '2 cloves'}], instructions: ['Season fish with herbs and garlic', 'Grill fish for 6-8 minutes per side', 'Toss vegetables with olive oil and grill', 'Serve fish with vegetables and lemon'] },
                    { id: 18, name: 'Lentil Soup', cuisine: 'Mediterranean', meal_type: 'lunch', diet_type: 'heart_friendly', prep_time: 10, cook_time: 25, cost: 25, nutrition_info: { calories: 200, protein: 12, carbs: 25, fat: 5 }, ingredients: [{name: 'Red Lentils', quantity: '1 cup'}, {name: 'Vegetable Broth', quantity: '4 cups'}, {name: 'Carrots', quantity: '2 medium'}, {name: 'Celery', quantity: '2 stalks'}, {name: 'Onion', quantity: '1 medium'}, {name: 'Cumin', quantity: '1 tsp'}], instructions: ['Sauté onions, carrots, and celery', 'Add lentils and broth', 'Simmer for 20 minutes until lentils are soft', 'Season with cumin and salt', 'Blend partially for a creamy texture'] },
                    { id: 19, name: 'Oatmeal with Berries', cuisine: 'Continental', meal_type: 'breakfast', diet_type: 'heart_friendly', prep_time: 5, cook_time: 10, cost: 20, nutrition_info: { calories: 220, protein: 8, carbs: 35, fat: 6 }, ingredients: [{name: 'Rolled Oats', quantity: '1/2 cup'}, {name: 'Milk', quantity: '1 cup'}, {name: 'Mixed Berries', quantity: '1/2 cup'}, {name: 'Honey', quantity: '1 tsp'}, {name: 'Nuts', quantity: '1 tbsp'}, {name: 'Cinnamon', quantity: '1/4 tsp'}], instructions: ['Cook oats with milk until creamy', 'Top with fresh berries', 'Drizzle with honey', 'Sprinkle with nuts and cinnamon'] },
                    { id: 20, name: 'Avocado Toast', cuisine: 'Continental', meal_type: 'breakfast', diet_type: 'heart_friendly', prep_time: 5, cook_time: 5, cost: 35, nutrition_info: { calories: 260, protein: 6, carbs: 20, fat: 18 }, ingredients: [{name: 'Whole Grain Bread', quantity: '2 slices'}, {name: 'Avocado', quantity: '1/2'}, {name: 'Lemon Juice', quantity: '1 tsp'}, {name: 'Cherry Tomatoes', quantity: '1/4 cup'}, {name: 'Red Pepper Flakes', quantity: '1/4 tsp'}, {name: 'Salt and Pepper', quantity: 'To taste'}], instructions: ['Toast bread until golden', 'Mash avocado with lemon juice, salt, and pepper', 'Spread avocado on toast', 'Top with cherry tomatoes and red pepper flakes'] },
                    
                    // Snack Recipes
                    { id: 21, name: 'Fruit Salad', cuisine: 'Continental', meal_type: 'snack', diet_type: 'veg', prep_time: 10, cook_time: 0, cost: 25, nutrition_info: { calories: 120, protein: 2, carbs: 25, fat: 1 }, ingredients: [{name: 'Apple', quantity: '1 medium'}, {name: 'Banana', quantity: '1 medium'}, {name: 'Orange', quantity: '1 medium'}, {name: 'Grapes', quantity: '1/2 cup'}, {name: 'Strawberries', quantity: '5-6'}, {name: 'Honey', quantity: '1 tsp'}], instructions: ['Wash and chop all fruits', 'Combine in a bowl', 'Drizzle with honey', 'Mix gently', 'Chill for 15 minutes before serving'] },
                    { id: 22, name: 'Veggie Sticks with Hummus', cuisine: 'Mediterranean', meal_type: 'snack', diet_type: 'veg', prep_time: 10, cook_time: 0, cost: 20, nutrition_info: { calories: 180, protein: 6, carbs: 20, fat: 8 }, ingredients: [{name: 'Carrot Sticks', quantity: '1 cup'}, {name: 'Celery Sticks', quantity: '1 cup'}, {name: 'Cucumber Slices', quantity: '1 cup'}, {name: 'Bell Pepper Strips', quantity: '1 cup'}, {name: 'Hummus', quantity: '1/2 cup'}, {name: 'Olive Oil', quantity: '1 tsp'}], instructions: ['Wash and cut vegetables into sticks', 'Arrange on a platter', 'Serve with hummus dip', 'Drizzle vegetables with olive oil', 'Season with salt and pepper'] },
                    { id: 23, name: 'Greek Yogurt Parfait', cuisine: 'Continental', meal_type: 'snack', diet_type: 'veg', prep_time: 5, cook_time: 0, cost: 30, nutrition_info: { calories: 220, protein: 15, carbs: 25, fat: 6 }, ingredients: [{name: 'Greek Yogurt', quantity: '1 cup'}, {name: 'Granola', quantity: '1/4 cup'}, {name: 'Mixed Berries', quantity: '1/2 cup'}, {name: 'Honey', quantity: '1 tbsp'}, {name: 'Almonds', quantity: '1 tbsp'}, {name: 'Cinnamon', quantity: '1/4 tsp'}], instructions: ['Layer yogurt in a glass', 'Add granola and berries', 'Drizzle with honey', 'Top with almonds and cinnamon', 'Serve immediately'] },
                    { id: 24, name: 'Roasted Nuts Mix', cuisine: 'Continental', meal_type: 'snack', diet_type: 'veg', prep_time: 5, cook_time: 10, cost: 40, nutrition_info: { calories: 320, protein: 12, carbs: 15, fat: 25 }, ingredients: [{name: 'Almonds', quantity: '1/4 cup'}, {name: 'Walnuts', quantity: '1/4 cup'}, {name: 'Cashews', quantity: '1/4 cup'}, {name: 'Pistachios', quantity: '1/4 cup'}, {name: 'Olive Oil', quantity: '1 tsp'}, {name: 'Sea Salt', quantity: '1/4 tsp'}], instructions: ['Preheat oven to 350°F', 'Mix nuts with olive oil and salt', 'Spread on baking sheet', 'Roast for 8-10 minutes', 'Cool before serving'] },
                    { id: 25, name: 'Smoothie Bowl', cuisine: 'Continental', meal_type: 'snack', diet_type: 'veg', prep_time: 5, cook_time: 0, cost: 35, nutrition_info: { calories: 280, protein: 8, carbs: 40, fat: 8 }, ingredients: [{name: 'Frozen Berries', quantity: '1 cup'}, {name: 'Banana', quantity: '1 medium'}, {name: 'Greek Yogurt', quantity: '1/2 cup'}, {name: 'Almond Milk', quantity: '1/4 cup'}, {name: 'Granola', quantity: '2 tbsp'}, {name: 'Chia Seeds', quantity: '1 tsp'}], instructions: ['Blend berries, banana, yogurt, and milk', 'Pour into bowl', 'Top with granola and chia seeds', 'Add fresh fruit toppings', 'Serve immediately'] },
                    
                    // Additional Breakfast Recipes
                    { id: 26, name: 'Chia Seed Pudding', cuisine: 'Continental', meal_type: 'breakfast', diet_type: 'veg', prep_time: 5, cook_time: 0, cost: 25, nutrition_info: { calories: 240, protein: 8, carbs: 30, fat: 10 }, ingredients: [{name: 'Chia Seeds', quantity: '3 tbsp'}, {name: 'Almond Milk', quantity: '1 cup'}, {name: 'Banana', quantity: '1/2'}, {name: 'Cinnamon', quantity: '1/4 tsp'}, {name: 'Vanilla Extract', quantity: '1/4 tsp'}, {name: 'Honey', quantity: '1 tsp'}], instructions: ['Mix chia seeds with almond milk', 'Add mashed banana and spices', 'Refrigerate overnight', 'Stir before serving', 'Top with fresh fruit'] },
                    { id: 27, name: 'Whole Grain Pancakes', cuisine: 'Continental', meal_type: 'breakfast', diet_type: 'veg', prep_time: 10, cook_time: 15, cost: 30, nutrition_info: { calories: 280, protein: 10, carbs: 35, fat: 8 }, ingredients: [{name: 'Whole Wheat Flour', quantity: '1 cup'}, {name: 'Oats', quantity: '1/2 cup'}, {name: 'Egg', quantity: '1'}, {name: 'Milk', quantity: '1 cup'}, {name: 'Banana', quantity: '1 medium'}, {name: 'Baking Powder', quantity: '1 tsp'}], instructions: ['Mix dry ingredients', 'Mash banana and mix with wet ingredients', 'Combine wet and dry ingredients', 'Cook pancakes on griddle', 'Serve with fresh fruit'] },
                    { id: 28, name: 'Vegetable Omelette', cuisine: 'Continental', meal_type: 'breakfast', diet_type: 'veg', prep_time: 5, cook_time: 10, cost: 25, nutrition_info: { calories: 220, protein: 18, carbs: 8, fat: 14 }, ingredients: [{name: 'Eggs', quantity: '3'}, {name: 'Spinach', quantity: '1 cup'}, {name: 'Tomato', quantity: '1/2'}, {name: 'Onion', quantity: '1/4'}, {name: 'Bell Pepper', quantity: '1/4'}, {name: 'Cheese', quantity: '2 tbsp'}], instructions: ['Whisk eggs with salt and pepper', 'Sauté vegetables until tender', 'Pour eggs over vegetables', 'Cook until set', 'Sprinkle with cheese and fold'] },
                    
                    // Additional Lunch Recipes
                    { id: 29, name: 'Mediterranean Quinoa Bowl', cuisine: 'Mediterranean', meal_type: 'lunch', diet_type: 'veg', prep_time: 15, cook_time: 15, cost: 45, nutrition_info: { calories: 380, protein: 12, carbs: 45, fat: 16 }, ingredients: [{name: 'Quinoa', quantity: '1 cup'}, {name: 'Chickpeas', quantity: '1/2 cup'}, {name: 'Cucumber', quantity: '1/2'}, {name: 'Tomatoes', quantity: '2 medium'}, {name: 'Feta Cheese', quantity: '50g'}, {name: 'Olive Oil', quantity: '2 tbsp'}], instructions: ['Cook quinoa according to package', 'Drain and rinse chickpeas', 'Chop vegetables', 'Combine all ingredients', 'Drizzle with olive oil and lemon'] },
                    { id: 30, name: 'Turkey Wrap', cuisine: 'Continental', meal_type: 'lunch', diet_type: 'non_veg', prep_time: 10, cook_time: 0, cost: 40, nutrition_info: { calories: 320, protein: 25, carbs: 30, fat: 12 }, ingredients: [{name: 'Whole Wheat Tortilla', quantity: '1 large'}, {name: 'Turkey Breast', quantity: '100g'}, {name: 'Lettuce', quantity: '1 cup'}, {name: 'Tomato', quantity: '1 medium'}, {name: 'Avocado', quantity: '1/4'}, {name: 'Mustard', quantity: '1 tbsp'}], instructions: ['Lay tortilla flat', 'Layer turkey and vegetables', 'Spread mustard and avocado', 'Roll tightly', 'Cut in half and serve'] }
                ],
                
                productDatabase: [
                    // Vegetarian Products
                    { 
                        id: 1, 
                        name: 'Organic Tofu', 
                        brand: 'Nature\'s Basket', 
                        category: 'Dairy', 
                        price: 30, 
                        discounted_price: 24,
                        original_price: 30,
                        discount_percentage: 20,
                        health_score: 85, 
                        diet_type: 'veg',
                        barcode: '8901234567890',
                        quantity: 200,
                        unit: 'g',
                        description: 'Organic tofu made from soybeans, high in protein',
                        nutrition_info: {
                            calories: 76,
                            protein: 8,
                            carbs: 2,
                            fat: 4
                        },
                        ingredients: [
                            { id: 1, name: 'Soybeans', safety_level: 'safe' },
                            { id: 2, name: 'Water', safety_level: 'safe' },
                            { id: 3, name: 'Coagulant', safety_level: 'moderate' }
                        ],
                        allergens: ['Soy'],
                        processed_level: 2,
                        health_insights: [
                            'Excellent source of plant-based protein',
                            'Contains all essential amino acids',
                            'Low in saturated fat and cholesterol'
                        ]
                    },
                    { 
                        id: 2, 
                        name: 'Almond Milk', 
                        brand: 'Silk', 
                        category: 'Beverages', 
                        price: 45, 
                        discounted_price: 36,
                        original_price: 45,
                        discount_percentage: 20,
                        health_score: 80, 
                        diet_type: 'veg',
                        barcode: '8901234567891',
                        quantity: 1,
                        unit: 'L',
                        description: 'Plant-based milk alternative made from almonds',
                        nutrition_info: {
                            calories: 30,
                            protein: 1,
                            carbs: 1,
                            fat: 2.5
                        },
                        ingredients: [
                            { id: 4, name: 'Almonds', safety_level: 'safe' },
                            { id: 5, name: 'Water', safety_level: 'safe' },
                            { id: 6, name: 'Calcium Carbonate', safety_level: 'safe' }
                        ],
                        allergens: ['Tree Nuts'],
                        processed_level: 3,
                        health_insights: [
                            'Lactose-free alternative to dairy milk',
                            'Fortified with calcium and vitamin D',
                            'Lower in calories than dairy milk'
                        ]
                    },
                    { 
                        id: 3, 
                        name: 'Quinoa', 
                        brand: 'Nature\'s Basket', 
                        category: 'Grains', 
                        price: 60, 
                        discounted_price: 48,
                        original_price: 60,
                        discount_percentage: 20,
                        health_score: 90, 
                        diet_type: 'veg',
                        barcode: '8901234567892',
                        quantity: 500,
                        unit: 'g',
                        description: 'High-protein grain, gluten-free',
                        nutrition_info: {
                            calories: 120,
                            protein: 4.4,
                            carbs: 21,
                            fat: 1.9
                        },
                        ingredients: [
                            { id: 7, name: 'Quinoa Seeds', safety_level: 'safe' }
                        ],
                        allergens: [],
                        processed_level: 1,
                        health_insights: [
                            'Complete protein source containing all nine essential amino acids',
                            'High in fiber and magnesium',
                            'Naturally gluten-free'
                        ]
                    },
                    { 
                        id: 4, 
                        name: 'Greek Yogurt', 
                        brand: 'Epigamia', 
                        category: 'Dairy', 
                        price: 35, 
                        discounted_price: 28,
                        original_price: 35,
                        discount_percentage: 20,
                        health_score: 80, 
                        diet_type: 'veg',
                        barcode: '8901234567893',
                        quantity: 200,
                        unit: 'g',
                        description: 'Creamy Greek yogurt high in protein',
                        nutrition_info: {
                            calories: 100,
                            protein: 17,
                            carbs: 6,
                            fat: 0.7
                        },
                        ingredients: [
                            { id: 8, name: 'Milk', safety_level: 'safe' },
                            { id: 9, name: 'Live Cultures', safety_level: 'safe' }
                        ],
                        allergens: ['Milk'],
                        processed_level: 2,
                        health_insights: [
                            'High in protein which helps with satiety',
                            'Contains probiotics for gut health',
                            'Good source of calcium and vitamin B12'
                        ]
                    },
                    { 
                        id: 5, 
                        name: 'Avocado', 
                        brand: 'Nature\'s Basket', 
                        category: 'Fruits', 
                        price: 40, 
                        discounted_price: 32,
                        original_price: 40,
                        discount_percentage: 20,
                        health_score: 85, 
                        diet_type: 'veg',
                        barcode: '8901234567894',
                        quantity: 2,
                        unit: 'pcs',
                        description: 'Fresh avocados, rich in healthy fats',
                        nutrition_info: {
                            calories: 160,
                            protein: 2,
                            carbs: 9,
                            fat: 15
                        },
                        ingredients: [
                            { id: 10, name: 'Avocado', safety_level: 'safe' }
                        ],
                        allergens: [],
                        processed_level: 1,
                        health_insights: [
                            'Rich in monounsaturated fats which are heart-healthy',
                            'High in potassium which helps regulate blood pressure',
                            'Contains fiber which aids digestion'
                        ]
                    },
                    
                    // Non-Vegetarian Products
                    { 
                        id: 6, 
                        name: 'Chicken Breast', 
                        brand: 'Fresho', 
                        category: 'Meat', 
                        price: 75, 
                        discounted_price: 60,
                        original_price: 75,
                        discount_percentage: 20,
                        health_score: 75, 
                        diet_type: 'non_veg',
                        barcode: '8901234567895',
                        quantity: 500,
                        unit: 'g',
                        description: 'Fresh chicken breast, boneless and skinless',
                        nutrition_info: {
                            calories: 165,
                            protein: 31,
                            carbs: 0,
                            fat: 3.6
                        },
                        ingredients: [
                            { id: 11, name: 'Chicken', safety_level: 'safe' }
                        ],
                        allergens: [],
                        processed_level: 1,
                        health_insights: [
                            'Excellent source of lean protein',
                            'Low in fat and calories',
                            'Rich in niacin and vitamin B6'
                        ]
                    },
                    { 
                        id: 7, 
                        name: 'Salmon Fillet', 
                        brand: 'Seafood Co.', 
                        category: 'Seafood', 
                        price: 175, 
                        discounted_price: 140,
                        original_price: 175,
                        discount_percentage: 20,
                        health_score: 85, 
                        diet_type: 'non_veg',
                        barcode: '8901234567896',
                        quantity: 300,
                        unit: 'g',
                        description: 'Fresh Atlantic salmon fillet',
                        nutrition_info: {
                            calories: 208,
                            protein: 22,
                            carbs: 0,
                            fat: 13
                        },
                        ingredients: [
                            { id: 12, name: 'Salmon', safety_level: 'safe' }
                        ],
                        allergens: ['Fish'],
                        processed_level: 1,
                        health_insights: [
                            'Rich in omega-3 fatty acids which support heart and brain health',
                            'Excellent source of high-quality protein',
                            'Contains vitamin D which is rare in food sources'
                        ]
                    },
                    { 
                        id: 8, 
                        name: 'Eggs', 
                        brand: 'Country Eggs', 
                        category: 'Dairy', 
                        price: 30, 
                        discounted_price: 24,
                        original_price: 30,
                        discount_percentage: 20,
                        health_score: 70, 
                        diet_type: 'non_veg',
                        barcode: '8901234567897',
                        quantity: 12,
                        unit: 'pcs',
                        description: 'Farm-fresh eggs',
                        nutrition_info: {
                            calories: 155,
                            protein: 13,
                            carbs: 1.1,
                            fat: 11
                        },
                        ingredients: [
                            { id: 13, name: 'Eggs', safety_level: 'safe' }
                        ],
                        allergens: ['Eggs'],
                        processed_level: 1,
                        health_insights: [
                            'Complete protein source with all essential amino acids',
                            'Rich in choline which is important for brain health',
                            'Contains lutein and zeaxanthin which support eye health'
                        ]
                    },
                    { 
                        id: 9, 
                        name: 'Lean Beef', 
                        brand: 'Fresho', 
                        category: 'Meat', 
                        price: 125, 
                        discounted_price: 100,
                        original_price: 125,
                        discount_percentage: 20,
                        health_score: 65, 
                        diet_type: 'non_veg',
                        barcode: '8901234567898',
                        quantity: 500,
                        unit: 'g',
                        description: 'Lean beef cuts, low fat',
                        nutrition_info: {
                            calories: 250,
                            protein: 26,
                            carbs: 0,
                            fat: 15
                        },
                        ingredients: [
                            { id: 14, name: 'Beef', safety_level: 'moderate' }
                        ],
                        allergens: [],
                        processed_level: 2,
                        health_insights: [
                            'Excellent source of iron which helps prevent anemia',
                            'High in vitamin B12 which is important for nerve function',
                            'Contains creatine which supports muscle growth'
                        ]
                    },
                    { 
                        id: 10, 
                        name: 'Tuna', 
                        brand: 'Seafood Co.', 
                        category: 'Seafood', 
                        price: 90, 
                        discounted_price: 72,
                        original_price: 90,
                        discount_percentage: 20,
                        health_score: 80, 
                        diet_type: 'non_veg',
                        barcode: '8901234567899',
                        quantity: 200,
                        unit: 'g',
                        description: 'Fresh tuna steaks',
                        nutrition_info: {
                            calories: 144,
                            protein: 30,
                            carbs: 0,
                            fat: 1
                        },
                        ingredients: [
                            { id: 15, name: 'Tuna', safety_level: 'moderate' }
                        ],
                        allergens: ['Fish'],
                        processed_level: 1,
                        health_insights: [
                            'Very high in protein and low in fat',
                            'Good source of omega-3 fatty acids',
                            'Contains selenium which acts as an antioxidant'
                        ]
                    },
                    
                    // Heart-Friendly Products
                    { 
                        id: 11, 
                        name: 'Olive Oil', 
                        brand: 'Figaro', 
                        category: 'Condiments', 
                        price: 110, 
                        discounted_price: 88,
                        original_price: 110,
                        discount_percentage: 20,
                        health_score: 90, 
                        diet_type: 'heart_friendly',
                        barcode: '8901234567900',
                        quantity: 500,
                        unit: 'ml',
                        description: 'Extra virgin olive oil, cold pressed',
                        nutrition_info: {
                            calories: 884,
                            protein: 0,
                            carbs: 0,
                            fat: 100
                        },
                        ingredients: [
                            { id: 16, name: 'Olives', safety_level: 'safe' }
                        ],
                        allergens: [],
                        processed_level: 1,
                        health_insights: [
                            'Rich in monounsaturated fats which are heart-healthy',
                            'Contains antioxidants that help reduce inflammation',
                            'May help lower bad cholesterol (LDL) levels'
                        ]
                    },
                    { 
                        id: 12, 
                        name: 'Walnuts', 
                        brand: 'Nutraj', 
                        category: 'Snacks', 
                        price: 90, 
                        discounted_price: 72,
                        original_price: 90,
                        discount_percentage: 20,
                        health_score: 85, 
                        diet_type: 'heart_friendly',
                        barcode: '8901234567901',
                        quantity: 200,
                        unit: 'g',
                        description: 'Premium walnuts, rich in omega-3',
                        nutrition_info: {
                            calories: 654,
                            protein: 15,
                            carbs: 14,
                            fat: 65
                        },
                        ingredients: [
                            { id: 17, name: 'Walnuts', safety_level: 'safe' }
                        ],
                        allergens: ['Tree Nuts'],
                        processed_level: 1,
                        health_insights: [
                            'One of the best plant sources of omega-3 fatty acids',
                            'High in antioxidants that fight oxidative damage',
                            'May improve brain health and reduce inflammation'
                        ]
                    },
                    { 
                        id: 13, 
                        name: 'Oats', 
                        brand: 'Quaker', 
                        category: 'Grains', 
                        price: 45, 
                        discounted_price: 36,
                        original_price: 45,
                        discount_percentage: 20,
                        health_score: 85, 
                        diet_type: 'heart_friendly',
                        barcode: '8901234567902',
                        quantity: 1,
                        unit: 'kg',
                        description: 'Rolled oats, high in fiber',
                        nutrition_info: {
                            calories: 389,
                            protein: 17,
                            carbs: 66,
                            fat: 7
                        },
                        ingredients: [
                            { id: 18, name: 'Oats', safety_level: 'safe' }
                        ],
                        allergens: ['Gluten'],
                        processed_level: 2,
                        health_insights: [
                            'High in beta-glucan fiber which helps lower cholesterol',
                            'Contains antioxidants that protect against heart disease',
                            'Helps regulate blood sugar levels'
                        ]
                    },
                    { 
                        id: 14, 
                        name: 'Blueberries', 
                        brand: 'Nature\'s Basket', 
                        category: 'Fruits', 
                        price: 75, 
                        discounted_price: 60,
                        original_price: 75,
                        discount_percentage: 20,
                        health_score: 90, 
                        diet_type: 'heart_friendly',
                        barcode: '8901234567903',
                        quantity: 200,
                        unit: 'g',
                        description: 'Fresh blueberries, antioxidant-rich',
                        nutrition_info: {
                            calories: 57,
                            protein: 0.7,
                            carbs: 14,
                            fat: 0.3
                        },
                        ingredients: [
                            { id: 19, name: 'Blueberries', safety_level: 'safe' }
                        ],
                        allergens: [],
                        processed_level: 1,
                        health_insights: [
                            'One of the highest antioxidant levels among all fruits',
                            'May help lower blood pressure and improve brain function',
                            'Low in calories but high in nutrients'
                        ]
                    },
                    { 
                        id: 15, 
                        name: 'Flax Seeds', 
                        brand: 'Nutraj', 
                        category: 'Snacks', 
                        price: 55, 
                        discounted_price: 44,
                        original_price: 55,
                        discount_percentage: 20,
                        health_score: 85, 
                        diet_type: 'heart_friendly',
                        barcode: '8901234567904',
                        quantity: 200,
                        unit: 'g',
                        description: 'Ground flax seeds, high in omega-3',
                        nutrition_info: {
                            calories: 534,
                            protein: 18,
                            carbs: 29,
                            fat: 42
                        },
                        ingredients: [
                            { id: 20, name: 'Flax Seeds', safety_level: 'safe' }
                        ],
                        allergens: [],
                        processed_level: 1,
                        health_insights: [
                            'Rich in alpha-linolenic acid (ALA), a type of omega-3 fatty acid',
                            'High in lignans which have antioxidant properties',
                            'Good source of dietary fiber which promotes digestive health'
                        ]
                    }
                ],
                
                // Discount Database
                discountDatabase: [
                    {
                        id: 1,
                        title: 'Healthy Start',
                        description: 'Get 20% off on all healthy food items',
                        code: 'HEALTHY20',
                        percentage: 20,
                        minAmount: 200,
                        maxDiscount: 100,
                        start_date: new Date().toISOString().split('T')[0],
                        expiry_date: new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
                        applicableItems: 'all',
                        specificItems: '',
                        isActive: true
                    },
                    {
                        id: 2,
                        title: 'Weekend Special',
                        description: 'Get 15% off on all products',
                        code: 'WEEKEND15',
                        percentage: 15,
                        minAmount: 150,
                        maxDiscount: 75,
                        start_date: new Date().toISOString().split('T')[0],
                        expiry_date: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
                        applicableItems: 'products',
                        specificItems: '',
                        isActive: true
                    },
                    {
                        id: 3,
                        title: 'Recipe Deal',
                        description: 'Get 25% off on all recipes',
                        code: 'RECIPE25',
                        percentage: 25,
                        minAmount: 100,
                        maxDiscount: 50,
                        start_date: new Date().toISOString().split('T')[0],
                        expiry_date: new Date(Date.now() + 14 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
                        applicableItems: 'recipes',
                        specificItems: '',
                        isActive: true
                    }
                ],
                
                init() {
                    try {
                        // Check for saved token
                        const savedToken = localStorage.getItem('token');
                        const savedRole = localStorage.getItem('userRole');
                        
                        if (savedToken) {
                            this.token = savedToken;
                            this.userRole = savedRole || 'user';
                            this.isLoggedIn = true;
                            // Restore user data from localStorage
                            try {
                                const savedUserData = localStorage.getItem('userData');
                                if (savedUserData) {
                                    this.user = JSON.parse(savedUserData);
                                }
                            } catch(e) {}
                            this.loadUserProfile();
                            
                            // Set initial section based on role
                            if (this.userRole === 'admin') {
                                this.currentSection = 'adminDashboard';
                            } else {
                                this.currentSection = 'dashboard';
                            }
                        } else {
                            // Set home section for non-logged in users
                            this.currentSection = 'home';
                        }

                        // Check for dark mode preference
                        if (localStorage.getItem('darkMode') === 'true' || 
                            (!localStorage.getItem('darkMode') && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
                            this.darkMode = true;
                            document.documentElement.classList.add('dark');
                        }

                        // Initialize charts when nutrition tab is opened
                        this.$watch('currentSection', (value) => {
                            if (value === 'nutrition' && this.isLoggedIn && this.userRole === 'user') {
                                this.$nextTick(() => {
                                    this.initNutritionCharts();
                                });
                            }
                        });
                        
                        this.loadRecommendations();
                        this.loadHealthQuotes();
                    } catch (e) {
                        console.error('Initialization error:', e);
                        this.currentSection = 'home';
                    }
                },
                
                // Section Management
                showSection(sectionName) {
                    // Only allow section changes if logged in or if it's a public section
                    if (!this.isLoggedIn && !['home', 'features', 'about', 'contact'].includes(sectionName)) {
                        this.showLoginModal = true;
                        return;
                    }
                    
                    this.currentSection = sectionName;
                    
                    // Load data for specific sections
                    if (this.isLoggedIn) {
                        if (sectionName === 'dashboard') {
                            this.loadDashboardData();
                        } else if (sectionName === 'shopping') {
                            this.loadShoppingLists();
                            this.loadAvailableDiscounts();
                        } else if (sectionName === 'nutrition') {
                            this.loadNutritionLogs();
                            this.loadNutritionAnalytics();
                        } else if (sectionName === 'inventory') {
                            this.loadInventoryItems();
                            this.loadInventoryAlerts();
                        } else if (sectionName === 'barcode') {
                            // No specific loading needed for barcode scanner
                        } else if (sectionName === 'adminDashboard') {
                            this.loadAdminData();
                        } else if (sectionName === 'adminProducts') {
                            this.loadAdminProducts();
                        } else if (sectionName === 'adminRecipes') {
                            this.loadAdminRecipes();
                        } else if (sectionName === 'adminMealPlans') {
                            this.loadAdminUsers();
                        } else if (sectionName === 'adminUsers') {
                            this.loadAdminUsers();
                        } else if (sectionName === 'adminDiscounts') {
                            this.loadDiscounts();
                        } else if (sectionName === 'adminInventory') {
                            this.loadAdminInventoryUsers();
                            this.loadAdminProducts();
                        }
                    }
                },
                
                // Dark Mode
                toggleDarkMode() {
                    this.darkMode = !this.darkMode;
                    document.documentElement.classList.toggle('dark');
                    localStorage.setItem('darkMode', this.darkMode);
                },
                
                // Authentication
                async login() {
                    this.loginLoading = true;
                    this.loginError = '';
                    
                    try {
                        if (!this.loginForm.username || !this.loginForm.password) {
                            this.loginError = 'Please enter username and password';
                            this.loginLoading = false;
                            return;
                        }
                        
                        // Call real backend login API
                        const response = await fetch('/api/login', {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({
                                username: this.loginForm.username,
                                password: this.loginForm.password,
                                role: this.loginForm.role
                            })
                        });
                        
                        const data = await response.json();
                        
                        if (response.ok && data.access_token) {
                            // Real login successful - use JWT token from backend
                            this.token = data.access_token;
                            this.userRole = data.role || (data.user && data.user.is_admin ? 'admin' : 'user');
                            this.user = data.user;
                            
                            // Validate role matches selection
                            if (this.loginForm.role === 'admin' && this.userRole !== 'admin') {
                                this.loginError = 'Invalid credentials for admin account';
                                this.loginLoading = false;
                                return;
                            }
                            if (this.loginForm.role === 'user' && this.userRole !== 'user') {
                                this.loginError = 'Please use admin login for admin accounts';
                                this.loginLoading = false;
                                return;
                            }
                            
                            this.isLoggedIn = true;
                            
                            localStorage.setItem('token', this.token);
                            localStorage.setItem('userRole', this.userRole);
                            localStorage.setItem('userData', JSON.stringify(this.user));
                            
                            this.showLoginModal = false;
                            this.showNotification('success', 'Login Successful', `Welcome back to HealthyMeal, ${this.user.username}!`);
                            
                            // Load user data
                            this.loadUserProfile();
                            
                            // Navigate based on role
                            if (this.userRole === 'admin') {
                                this.showSection('adminDashboard');
                                this.loadAdminData();
                            } else {
                                this.showSection('dashboard');
                                this.loadDashboardData();
                            }
                        } else {
                            // Login failed - show error from backend
                            this.loginError = data.message || 'Invalid username or password';
                        }
                    } catch (error) {
                        console.error('Login error:', error);
                        // Fallback to demo mode if backend is not available
                        this.loginError = 'Unable to connect to server. Please check if the backend is running.';
                    } finally {
                        this.loginLoading = false;
                    }
                },
                
                async register() {
                    this.registerLoading = true;
                    
                    try {
                        // Validate passwords match
                        if (this.registerForm.password !== this.registerForm.confirmPassword) {
                            this.showNotification('error', 'Registration Failed', 'Passwords do not match');
                            this.registerLoading = false;
                            return;
                        }
                        
                        if (this.registerForm.password.length < 8) {
                            this.showNotification('error', 'Registration Failed', 'Password must be at least 8 characters');
                            this.registerLoading = false;
                            return;
                        }
                        
                        if (!this.registerForm.username || !this.registerForm.email || !this.registerForm.password) {
                            this.showNotification('error', 'Registration Failed', 'Please fill all required fields');
                            this.registerLoading = false;
                            return;
                        }
                        
                        // Call real backend register API
                        const response = await fetch('/api/register', {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({
                                username: this.registerForm.username,
                                email: this.registerForm.email,
                                password: this.registerForm.password
                            })
                        });
                        
                        const data = await response.json();
                        
                        if (response.ok && data.access_token) {
                            // Registration successful - use JWT token from backend
                            this.token = data.access_token;
                            this.userRole = 'user';
                            this.user = data.user;
                            this.isLoggedIn = true;
                            
                            localStorage.setItem('token', this.token);
                            localStorage.setItem('userRole', this.userRole);
                            localStorage.setItem('userData', JSON.stringify(this.user));
                            
                            this.showRegisterModal = false;
                            this.showNotification('success', 'Registration Successful', 'Welcome to HealthyMeal!');
                            
                            // Load user data
                            this.loadUserProfile();
                            
                            // Navigate to dashboard
                            this.showSection('dashboard');
                            this.loadDashboardData();
                        } else {
                            this.showNotification('error', 'Registration Failed', data.message || 'Registration failed');
                        }
                    } catch (error) {
                        console.error('Registration error:', error);
                        this.showNotification('error', 'Registration Failed', 'Unable to connect to server. Please check if the backend is running.');
                    } finally {
                        this.registerLoading = false;
                    }
                },
                
                logout() {
                    this.token = null;
                    this.user = null;
                    this.userRole = null;
                    this.isLoggedIn = false;
                    
                    // Navigate to home
                    this.showSection('home');
                    
                    localStorage.removeItem('token');
                    localStorage.removeItem('userRole');
                    localStorage.removeItem('userData');
                    
                    this.showNotification('info', 'Logged Out', 'You have been logged out successfully');
                },
                
                // User Profile
                async loadUserProfile() {
                    if (!this.token) return;
                    
                    try {
                        // Simulate API call
                        await new Promise(resolve => setTimeout(resolve, 500));
                        
                        // For demo purposes, we already have the user data from login
                    } catch (error) {
                        console.error('Error loading user profile:', error);
                    }
                },
                
                // Dashboard Data
                async loadDashboardData() {
                    if (!this.token || this.userRole !== 'user') return;
                    
                    try {
                        // Simulate API call
                        await new Promise(resolve => setTimeout(resolve, 500));
                        
                        // Set some mock data
                        this.todayCalories = Math.floor(Math.random() * 1000) + 1000;
                        this.todayWater = (Math.random() * 2 + 1).toFixed(1);
                        this.activeMealPlans = Math.floor(Math.random() * 3) + 1;
                        
                        // Create sample recent activities
                        this.recentActivities = [
                            {
                                id: 1,
                                description: 'Added product: Amul Butter',
                                time: '2 hours ago'
                            },
                            {
                                id: 2,
                                description: 'Created meal plan for 7 days',
                                time: 'Yesterday'
                            },
                            {
                                id: 3,
                                description: 'Logged nutrition for today',
                                time: '2 days ago'
                            }
                        ];
                    } catch (error) {
                        console.error('Error loading dashboard data:', error);
                    }
                },
                
                // Admin Data
                async loadAdminData() {
                    if (!this.token || this.userRole !== 'admin') return;
                    
                    try {
                        // Load all admin data in parallel
                        await Promise.all([
                            this.loadAdminStats(),
                            this.loadAdminUsers(),
                            this.loadAdminProducts(),
                            this.loadAdminRecipes(),
                            this.loadDiscounts()
                        ]);
                    } catch (error) {
                        console.error('Error loading admin data:', error);
                    }
                },
                
                // Admin Inventory Management
                async loadAdminInventoryUsers() {
                    if (!this.token || this.userRole !== 'admin') {
                        console.warn('loadAdminInventoryUsers: Not authenticated or not admin');
                        return;
                    }
                    try {
                        console.log('Loading admin inventory users...');
                        const response = await fetch('/api/admin/inventory/users', {
                            headers: { 'Authorization': `Bearer ${this.token}` }
                        });
                        console.log('Response status:', response.status);
                        
                        if (response.ok) {
                            const data = await response.json();
                            console.log('Inventory users data:', data);
                            this.adminInventoryUsers = data.users || [];
                            console.log('Loaded users count:', this.adminInventoryUsers.length);
                        } else {
                            const errorData = await response.text();
                            console.error('Error response:', response.status, errorData);
                            this.showNotification('error', 'Error', 'Failed to load users. Status: ' + response.status);
                        }
                    } catch (error) {
                        console.error('Error loading inventory users:', error);
                        this.showNotification('error', 'Error', 'Failed to load inventory users: ' + error.message);
                    }
                },
                
                async viewUserInventory(userId) {
                    if (!this.token || this.userRole !== 'admin') return;
                    try {
                        this.selectedUserInventory = null;
                        // Load user inventory
                        const inventoryResponse = await fetch(`/api/admin/users/${userId}/inventory`, {
                            headers: { 'Authorization': `Bearer ${this.token}` }
                        });
                        
                        // Load user meal plans
                        const mealPlansResponse = await fetch(`/api/admin/users/${userId}/meal-plans`, {
                            headers: { 'Authorization': `Bearer ${this.token}` }
                        });
                        
                        if (inventoryResponse.ok) {
                            this.selectedUserInventory = await inventoryResponse.json();
                        } else {
                            const errData = await inventoryResponse.json();
                            this.showNotification('error', 'Error', errData.message || 'Failed to load inventory');
                            return;
                        }
                        
                        if (mealPlansResponse.ok && this.selectedUserInventory) {
                            const mealPlansData = await mealPlansResponse.json();
                            this.selectedUserInventory.meal_plans = mealPlansData.meal_plans || [];
                        }
                    } catch (error) {
                        console.error('Error loading user data:', error);
                        this.showNotification('error', 'Error', 'Failed to load user data');
                    }
                },
                
                openSendAlertToUser(userId, username) {
                    this.alertForm = {
                        alert_type: 'general',
                        message: '',
                        send_to: 'specific',
                        user_id: userId
                    };
                    this.adminInventoryTab = 'sendAlert';
                },
                
                openSendAlertForItem(item) {
                    const itemName = item.product ? item.product.name : 'Unknown Item';
                    let alertMsg = '';
                    if (item.expiry_date && new Date(item.expiry_date) < new Date()) {
                        alertMsg = `${itemName} has expired on ${this.formatDate(item.expiry_date)}. Please remove or replace it.`;
                        this.alertForm.alert_type = 'expired';
                    } else if (item.quantity <= item.min_threshold) {
                        alertMsg = `${itemName} is running low (${item.quantity} ${item.unit} remaining). Please restock soon.`;
                        this.alertForm.alert_type = 'low_stock';
                    } else if (item.expiry_date && (new Date(item.expiry_date) - new Date()) < 3*24*60*60*1000) {
                        alertMsg = `${itemName} expires on ${this.formatDate(item.expiry_date)}. Use it soon or it will go to waste.`;
                        this.alertForm.alert_type = 'expiring_soon';
                    } else {
                        alertMsg = `Reminder about ${itemName} in your inventory.`;
                        this.alertForm.alert_type = 'general';
                    }
                    this.alertForm.message = alertMsg;
                    // Find user_id from selectedUserInventory
                    if (this.selectedUserInventory && this.selectedUserInventory.user) {
                        this.alertForm.user_id = this.selectedUserInventory.user.id;
                        this.alertForm.send_to = 'specific';
                    }
                    this.adminInventoryTab = 'sendAlert';
                },
                
                async sendBulkAlert() {
                    if (!this.token || this.userRole !== 'admin') return;
                    if (!this.alertForm.message || !this.alertForm.alert_type) {
                        this.showNotification('error', 'Validation Error', 'Please fill all required fields');
                        return;
                    }
                    
                    this.sendingAlert = true;
                    try {
                        const payload = {
                            alert_type: this.alertForm.alert_type,
                            message: this.alertForm.message
                        };
                        
                        if (this.alertForm.send_to === 'specific' && this.alertForm.user_id) {
                            // Send to specific user
                            const response = await fetch('/api/admin/inventory/send-alert', {
                                method: 'POST',
                                headers: {
                                    'Content-Type': 'application/json',
                                    'Authorization': `Bearer ${this.token}`
                                },
                                body: JSON.stringify({
                                    user_id: parseInt(this.alertForm.user_id),
                                    alert_type: this.alertForm.alert_type,
                                    message: this.alertForm.message
                                })
                            });
                            
                            if (response.ok) {
                                this.showNotification('success', 'Alert Sent', 'Alert has been sent to the user');
                                this.alertForm = { alert_type: '', message: '', send_to: 'all', user_id: '' };
                            } else {
                                const data = await response.json();
                                this.showNotification('error', 'Failed', data.message || 'Failed to send alert');
                            }
                        } else {
                            // Send to all users
                            payload.send_to_all = true;
                            const response = await fetch('/api/admin/inventory/send-bulk-alert', {
                                method: 'POST',
                                headers: {
                                    'Content-Type': 'application/json',
                                    'Authorization': `Bearer ${this.token}`
                                },
                                body: JSON.stringify(payload)
                            });
                            
                            if (response.ok) {
                                const data = await response.json();
                                this.showNotification('success', 'Alerts Sent', `Alert sent to ${data.alerts_count} users`);
                                this.alertForm = { alert_type: '', message: '', send_to: 'all', user_id: '' };
                            } else {
                                const data = await response.json();
                                this.showNotification('error', 'Failed', data.message || 'Failed to send alerts');
                            }
                        }
                    } catch (error) {
                        console.error('Error sending alert:', error);
                        this.showNotification('error', 'Error', 'Failed to send alert');
                    } finally {
                        this.sendingAlert = false;
                    }
                },
                
                async adminAddInventoryItem() {
                    if (!this.token || this.userRole !== 'admin') return;
                    if (!this.adminInventoryForm.user_id || !this.adminInventoryForm.product_id || !this.adminInventoryForm.quantity) {
                        this.showNotification('error', 'Validation Error', 'Please fill all required fields (User, Product, Quantity)');
                        return;
                    }
                    this.inventoryLoading = true;
                    try {
                        const payload = {
                            user_id: parseInt(this.adminInventoryForm.user_id),
                            product_id: parseInt(this.adminInventoryForm.product_id),
                            quantity: parseFloat(this.adminInventoryForm.quantity),
                            unit: this.adminInventoryForm.unit,
                            min_threshold: parseFloat(this.adminInventoryForm.min_threshold) || 1,
                            expiry_date: this.adminInventoryForm.expiry_date || null,
                            location: this.adminInventoryForm.location || null,
                            notes: this.adminInventoryForm.notes || null
                        };
                        const response = await fetch('/api/admin/inventory/add', {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json',
                                'Authorization': `Bearer ${this.token}`
                            },
                            body: JSON.stringify(payload)
                        });
                        if (response.ok) {
                            const data = await response.json();
                            this.showNotification('success', 'Item Added', data.message || 'Inventory item added successfully');
                            // Reset form
                            this.adminInventoryForm = {
                                user_id: '',
                                product_id: '',
                                quantity: 0,
                                unit: 'pieces',
                                min_threshold: 1,
                                expiry_date: '',
                                location: '',
                                notes: ''
                            };
                            // Refresh data
                            this.loadAdminInventoryUsers();
                        } else {
                            const data = await response.json();
                            this.showNotification('error', 'Failed', data.message || 'Failed to add inventory item');
                        }
                    } catch (error) {
                        console.error('Error adding admin inventory item:', error);
                        this.showNotification('error', 'Error', 'Failed to add inventory item');
                    } finally {
                        this.inventoryLoading = false;
                    }
                },

                async addMealPlanToInventory(planId, userId) {
                    if (!this.token || this.userRole !== 'admin') return;
                    
                    if (!confirm('This will add all ingredients from the meal plan to the user\'s inventory. Continue?')) {
                        return;
                    }
                    
                    this.inventoryLoading = true;
                    try {
                        const response = await fetch(`/api/admin/users/${userId}/meal-plans/${planId}/add-to-inventory`, {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json',
                                'Authorization': `Bearer ${this.token}`
                            },
                            body: JSON.stringify({
                                send_alerts: true,
                                alert_types: ['restock', 'expire', 'freshness']
                            })
                        });
                        
                        if (response.ok) {
                            const data = await response.json();
                            this.showNotification('success', 'Ingredients Added', data.message || 'Ingredients added to inventory successfully');
                            // Refresh user inventory
                            this.viewUserInventory(userId);
                            this.loadAdminInventoryUsers();
                        } else {
                            const data = await response.json();
                            this.showNotification('error', 'Failed', data.message || 'Failed to add ingredients to inventory');
                        }
                    } catch (error) {
                        console.error('Error adding meal plan to inventory:', error);
                        this.showNotification('error', 'Error', 'Failed to add ingredients to inventory');
                    } finally {
                        this.inventoryLoading = false;
                    }
                },

                async scanBarcode() {
                    if (!this.token) return;
                    if (!this.barcodeScanner.barcode || this.barcodeScanner.barcode.trim().length < 3) {
                        this.showNotification('error', 'Invalid Barcode', 'Please enter a valid barcode to scan');
                        return;
                    }

                    this.barcodeScanner.loading = true;
                    this.barcodeScanner.result = null;

                    try {
                        const response = await fetch('/api/scan-barcode-enhanced', {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json',
                                'Authorization': `Bearer ${this.token}`
                            },
                            body: JSON.stringify({ barcode: this.barcodeScanner.barcode.trim() })
                        });

                        const data = await response.json();
                        if (response.ok && data.success) {
                            this.barcodeScanner.result = data;
                            this.$nextTick(() => {
                                this.renderBarcodeCharts(data.product);
                            });
                            this.showNotification('success', 'Barcode Scanned', `Product found: ${data.product.name}`);
                        } else {
                            this.barcodeScanner.result = data;
                            this.destroyBarcodeCharts();
                            this.showNotification('error', 'Scan Failed', data.message || 'Product not found');
                        }
                    } catch (error) {
                        console.error('Barcode scan error:', error);
                        this.destroyBarcodeCharts();
                        this.showNotification('error', 'Scan Failed', 'Unable to scan barcode at this time');
                    } finally {
                        this.barcodeScanner.loading = false;
                    }
                },

                destroyBarcodeCharts() {
                    if (this.barcodeScanner.nutritionChart) {
                        this.barcodeScanner.nutritionChart.destroy();
                        this.barcodeScanner.nutritionChart = null;
                    }
                    if (this.barcodeScanner.healthChart) {
                        this.barcodeScanner.healthChart.destroy();
                        this.barcodeScanner.healthChart = null;
                    }
                },

                renderBarcodeCharts(product) {
                    if (!product) return;
                    this.destroyBarcodeCharts();

                    const nutrition = product.nutrition_info || {};
                    const protein = Number(nutrition.protein || 0);
                    const carbs = Number(nutrition.carbs || 0);
                    const fat = Number(nutrition.fat || 0);
                    const score = Math.max(0, Math.min(100, Number(product.health_score || 0)));

                    const nutritionCanvas = document.getElementById('barcodeNutritionChart');
                    const healthCanvas = document.getElementById('barcodeHealthChart');
                    if (!nutritionCanvas || !healthCanvas) return;

                    this.barcodeScanner.nutritionChart = new Chart(nutritionCanvas.getContext('2d'), {
                        type: 'bar',
                        data: {
                            labels: ['Protein', 'Carbs', 'Fat'],
                            datasets: [{
                                label: 'g per serving',
                                data: [protein, carbs, fat],
                                backgroundColor: ['#10b981', '#3b82f6', '#f59e0b'],
                                borderRadius: 6
                            }]
                        },
                        options: {
                            responsive: true,
                            maintainAspectRatio: true,
                            aspectRatio: 1.7,
                            plugins: { legend: { display: false } },
                            scales: {
                                x: { grid: { display: false } },
                                y: { beginAtZero: true, grid: { color: 'rgba(148,163,184,0.2)' } }
                            }
                        }
                    });

                    this.barcodeScanner.healthChart = new Chart(healthCanvas.getContext('2d'), {
                        type: 'doughnut',
                        data: {
                            labels: ['Health Score', 'Remaining'],
                            datasets: [{
                                data: [score, 100 - score],
                                backgroundColor: ['#10b981', '#e5e7eb'],
                                borderWidth: 0
                            }]
                        },
                        options: {
                            cutout: '72%',
                            responsive: true,
                            maintainAspectRatio: true,
                            aspectRatio: 1.2,
                            plugins: {
                                legend: { display: false },
                                tooltip: { enabled: true }
                            }
                        }
                    });
                },

                async addScannedProductToInventory() {
                    if (!this.token || !this.barcodeScanner.result || !this.barcodeScanner.result.product) return;

                    try {
                        const product = this.barcodeScanner.result.product;
                        const expiryDate = new Date();
                        expiryDate.setDate(expiryDate.getDate() + 7);

                        const response = await fetch('/api/inventory', {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json',
                                'Authorization': `Bearer ${this.token}`
                            },
                            body: JSON.stringify({
                                product_id: product.id,
                                quantity: 1,
                                unit: product.serving_size_unit || 'pcs',
                                min_threshold: 1,
                                expiry_date: expiryDate.toISOString().split('T')[0],
                                notes: 'Added from barcode scan'
                            })
                        });

                        if (response.ok) {
                            this.showNotification('success', 'Added to Inventory', `${product.name} has been added to your inventory`);
                            this.loadInventoryItems();
                        } else {
                            const data = await response.json();
                            this.showNotification('error', 'Add Failed', data.message || 'Could not add product to inventory');
                        }
                    } catch (error) {
                        console.error('Error adding scanned product to inventory:', error);
                        this.showNotification('error', 'Add Failed', 'An error occurred while adding product to inventory');
                    }
                },

                getProcessingLevelText(level) {
                    const levels = ['Minimally Processed', 'Lightly Processed', 'Moderately Processed', 'Highly Processed', 'Ultra Processed'];
                    return levels[level - 1] || 'Unknown';
                },
                
                // Meal Plan
                toggleMealFilter(filter) {
                    const index = this.mealPlanFilters.indexOf(filter);
                    if (index === -1) {
                        this.mealPlanFilters.push(filter);
                    } else {
                        this.mealPlanFilters.splice(index, 1);
                    }
                },
                
                async generateMealPlan() {
                    if (!this.token || this.userRole !== 'user') return;
                    
                    this.mealPlanGenerating = true;
                    
                    try {
                        // Prepare meal plan payload
                        const startDate = new Date();
                        const endDate = new Date();
                        endDate.setDate(startDate.getDate() + parseInt(this.mealPlanForm.duration));
                        
                        const payload = {
                            name: `${this.mealPlanForm.duration} Day Meal Plan`,
                            start_date: startDate.toISOString().split('T')[0],
                            end_date: endDate.toISOString().split('T')[0],
                            duration_days: parseInt(this.mealPlanForm.duration),
                            diet_type: this.mealPlanFilters.length > 0 ? this.mealPlanFilters[0] : 'all',
                            notes: 'Generated from meal planner'
                        };
                        
                        // Create meal plan via API
                        const response = await fetch('/api/meal-plan', {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json',
                                'Authorization': `Bearer ${this.token}`
                            },
                            body: JSON.stringify(payload)
                        });
                        
                        if (response.ok) {
                            const data = await response.json();
                            const mealPlan = data.meal_plan || data;
                            
                            this.mealPlans.unshift(mealPlan);
                            this.lastGeneratedMealPlanId = mealPlan.id;
                            
                            // Extract ingredients from the meal plan and add to inventory
                            if (mealPlan.meals) {
                                const ingredients = {};
                                
                                // Aggregate all ingredients across all meals
                                Object.values(mealPlan.meals).forEach(dayMeals => {
                                    ['breakfast', 'lunch', 'dinner', 'snack'].forEach(mealType => {
                                        const meal = dayMeals[mealType];
                                        if (meal && meal.ingredients) {
                                            meal.ingredients.forEach(ing => {
                                                const name = ing.name || ing;
                                                ingredients[name] = (ingredients[name] || 0) + 1;
                                            });
                                        }
                                    });
                                });
                                
                                // Add aggregated ingredients to inventory
                                for (const [ingredientName, quantity] of Object.entries(ingredients)) {
                                    try {
                                        // Find a product that matches this ingredient
                                        const product = this.productDatabase.find(p => 
                                            p.name.toLowerCase().includes(ingredientName.toLowerCase()) ||
                                            ingredientName.toLowerCase().includes(p.name.toLowerCase())
                                        );
                                        
                                        if (product) {
                                            // Add to inventory with expiry date
                                            const expiryDate = new Date();
                                            expiryDate.setDate(expiryDate.getDate() + 7); // 7 days default expiry
                                            
                                            await fetch('/api/inventory', {
                                                method: 'POST',
                                                headers: {
                                                    'Content-Type': 'application/json',
                                                    'Authorization': `Bearer ${this.token}`
                                                },
                                                body: JSON.stringify({
                                                    product_id: product.id,
                                                    quantity: quantity,
                                                    unit: 'pcs',
                                                    min_threshold: 1,
                                                    expiry_date: expiryDate.toISOString().split('T')[0],
                                                    notes: `Added from meal plan`
                                                })
                                            });
                                        }
                                    } catch (err) {
                                        console.error(`Error adding ingredient to inventory: ${ingredientName}`, err);
                                    }
                                }
                            }
                            
                            this.showNotification('success', 'Meal Plan Generated', `Generated: ${mealPlan.name}. Ingredients also synced to inventory.`);
                        } else {
                            // Fallback to local generation if API fails
                            const mealPlan = this.generateLocalMealPlan();
                            this.mealPlans.unshift(mealPlan);
                            this.lastGeneratedMealPlanId = mealPlan.id;
                            this.showNotification('success', 'Meal Plan Generated', `Generated: ${mealPlan.name}`);
                        }
                    } catch (error) {
                        console.error('Error generating meal plan:', error);
                        // Fallback to local generation
                        const mealPlan = this.generateLocalMealPlan();
                        this.mealPlans.unshift(mealPlan);
                        this.lastGeneratedMealPlanId = mealPlan.id;
                        this.showNotification('info', 'Meal Plan Generated', `Generated: ${mealPlan.name} (local mode)`);
                    } finally {
                        this.mealPlanGenerating = false;
                    }
                },
                
                generateLocalMealPlan() {
                    // Fallback local meal plan generation
                    const mealPlanId = Math.floor(Math.random() * 1000);
                    const startDate = new Date();
                    const endDate = new Date();
                    endDate.setDate(startDate.getDate() + parseInt(this.mealPlanForm.duration));
                    const activePreferences = this.mealPlanFilters.length > 0 ? this.mealPlanFilters.join(', ') : 'balanced';
                    
                    const mealPlan = {
                        id: mealPlanId,
                        name: `${this.mealPlanForm.duration}-Day ${activePreferences} Plan`,
                        start_date: startDate.toISOString().split('T')[0],
                        end_date: endDate.toISOString().split('T')[0],
                        total_cost: this.mealPlanForm.budgetOverride ? 
                            parseFloat(this.mealPlanForm.weeklyBudget) * (this.mealPlanForm.duration / 7) : 
                            500 * (this.mealPlanForm.duration / 7),
                        total_calories: 2000 * parseInt(this.mealPlanForm.duration),
                        meals: {}
                    };
                    
                    // Filter recipes based on selected meal types
                    let filteredRecipes = this.recipeDatabase;
                    if (this.mealPlanFilters.length > 0) {
                        filteredRecipes = this.recipeDatabase.filter(recipe => {
                            const recipeTags = (recipe.health_tags || []).map(t => String(t).toLowerCase());
                            return this.mealPlanFilters.some(filter => {
                                if (recipe.diet_type === filter) return true;
                                if (filter === 'weight_loss') return recipeTags.includes('low_calorie') || recipeTags.includes('high_fiber');
                                if (filter === 'muscle_gain') return recipeTags.includes('high_protein');
                                if (filter === 'diabetic_friendly') return recipeTags.includes('low_sugar') || recipeTags.includes('high_fiber');
                                if (filter === 'vegan') return recipeTags.includes('vegan');
                                return false;
                            });
                        });
                    }
                    
                    // Group recipes by meal type
                    const breakfastRecipes = filteredRecipes.filter(r => r.meal_type === 'breakfast');
                    const lunchRecipes = filteredRecipes.filter(r => r.meal_type === 'lunch');
                    const dinnerRecipes = filteredRecipes.filter(r => r.meal_type === 'dinner');
                    const snackRecipes = filteredRecipes.filter(r => r.meal_type === 'snack');
                    
                    const getRecipeForMeal = (recipes, usedRecipes, dayIndex, lastUsedId = null, seedOffset = 0) => {
                        if (recipes.length === 0) return filteredRecipes[dayIndex % filteredRecipes.length];
                        const availableRecipes = recipes.filter(r => !usedRecipes.includes(r.id) && r.id !== lastUsedId);
                        if (availableRecipes.length > 0) {
                            const idx = (dayIndex * 2 + seedOffset) % availableRecipes.length;
                            return availableRecipes[idx];
                        }
                        usedRecipes.length = 0;
                        const fallback = recipes.filter(r => r.id !== lastUsedId);
                        const pool = fallback.length > 0 ? fallback : recipes;
                        const idx = (dayIndex + seedOffset) % pool.length;
                        return pool[idx];
                    };
                    
                    const usedBreakfast = [];
                    const usedLunch = [];
                    const usedDinner = [];
                    const usedSnack = [];
                    let prevBreakfastId = null;
                    let prevLunchId = null;
                    let prevDinnerId = null;
                    let prevSnackId = null;
                    
                    // Generate meals for each day
                    for (let i = 0; i < parseInt(this.mealPlanForm.duration); i++) {
                        const currentDate = new Date();
                        currentDate.setDate(startDate.getDate() + i);
                        const dateStr = currentDate.toISOString().split('T')[0];
                        
                        const breakfast = getRecipeForMeal(breakfastRecipes, usedBreakfast, i, prevBreakfastId, 1);
                        const lunch = getRecipeForMeal(lunchRecipes, usedLunch, i, prevLunchId, 2);
                        const dinner = getRecipeForMeal(dinnerRecipes, usedDinner, i, prevDinnerId, 3);
                        const snack = getRecipeForMeal(snackRecipes, usedSnack, i, prevSnackId, 4);
                        
                        usedBreakfast.push(breakfast.id);
                        usedLunch.push(lunch.id);
                        usedDinner.push(dinner.id);
                        usedSnack.push(snack.id);
                        prevBreakfastId = breakfast.id;
                        prevLunchId = lunch.id;
                        prevDinnerId = dinner.id;
                        prevSnackId = snack.id;
                        
                        mealPlan.meals[dateStr] = {
                            breakfast: breakfast,
                            lunch: lunch,
                            dinner: dinner,
                            snack: snack
                        };
                    }
                    
                    return mealPlan;
                },
                
                viewMealPlanDetails(plan) {
                    this.viewingMealPlan = plan;
                    this.showViewMealPlanModal = true;
                },
                
                async editMealPlan(plan) {
                    this.showNotification('info', 'Read Only', 'Meal plans are read-only for users.');
                },
                
                async deleteMealPlan(planId) {
                    if (!this.token || this.userRole !== 'user') return;
                    
                    if (!confirm('Are you sure you want to delete this meal plan?')) return;
                    
                    try {
                        // Simulate API call
                        await new Promise(resolve => setTimeout(resolve, 500));
                        
                        this.mealPlans = this.mealPlans.filter(plan => plan.id !== planId);
                        this.showNotification('success', 'Deleted', 'Meal plan deleted successfully');
                    } catch (error) {
                        console.error('Error deleting meal plan:', error);
                        this.showNotification('error', 'Error', 'An error occurred while deleting the meal plan');
                    }
                },
                
                async generateShoppingList(planId = null) {
                    if (!this.token || this.userRole !== 'user') return;
                    
                    try {
                        const targetPlanId = planId || this.lastGeneratedMealPlanId;
                        // Find the meal plan
                        const plan = this.mealPlans.find(p => p.id === targetPlanId) || this.mealPlans[0];
                        if (!plan) {
                            this.showNotification('error', 'Error', 'Meal plan not found');
                            return;
                        }
                        
                        // Simulate API call
                        await new Promise(resolve => setTimeout(resolve, 1000));
                        
                        // Create a mock shopping list with ingredients
                        const shoppingListId = Math.floor(Math.random() * 1000);
                        const shoppingList = {
                            id: shoppingListId,
                            name: `Shopping List for ${plan.name}`,
                            meal_plan_id: plan.id,
                            total_cost: 0,
                            is_ordered: false,
                            items: []
                        };
                        
                        // Extract ingredients from all meals in the plan
                        const ingredientMap = new Map();
                        
                        for (const [date, meals] of Object.entries(plan.meals)) {
                            const allMeals = [meals.breakfast, meals.lunch, meals.dinner, meals.snack];
                            
                            for (const meal of allMeals) {
                                if (meal && meal.ingredients) {
                                    for (const ingredient of meal.ingredients) {
                                        const name = ingredient.name;
                                        if (ingredientMap.has(name)) {
                                            const existing = ingredientMap.get(name);
                                            existing.quantity = this.addQuantities(existing.quantity, ingredient.quantity);
                                        } else {
                                            const unit = this.guessUnit(ingredient.quantity);
                                            const catalogItem = this.productDatabase.find(p => String(p.name || '').toLowerCase() === String(name || '').toLowerCase());
                                            const derivedUnitPrice = catalogItem && catalogItem.price ? parseFloat(catalogItem.price) : this.estimateItemPrice(name, ingredient.quantity, unit);
                                            ingredientMap.set(name, {
                                                id: Math.floor(Math.random() * 1000),
                                                name: name,
                                                quantity: ingredient.quantity,
                                                unit: unit,
                                                checked: false,
                                                unit_price: derivedUnitPrice,
                                                health_indicator: this.estimateIngredientHealth(name)
                                            });
                                        }
                                    }
                                }
                            }
                        }
                        
                        // Convert map to array and calculate total cost
                        shoppingList.items = Array.from(ingredientMap.values());
                        shoppingList.total_cost = parseFloat(this.recalculateShoppingListCost(shoppingList));
                        
                        this.shoppingLists.unshift(shoppingList);
                        this.showNotification('success', 'Shopping List Generated', 'Your shopping list has been created successfully');
                    } catch (error) {
                        console.error('Error generating shopping list:', error);
                        this.showNotification('error', 'Generation Failed', 'An error occurred while generating the shopping list');
                    }
                },
                
                // Helper method to add quantities
                addQuantities(q1, q2) {
                    // Parse quantities to get numeric values
                    const getNumericValue = (quantity) => {
                        if (!quantity) return 0;
                        
                        // Handle different quantity formats
                        if (typeof quantity === 'string') {
                            // Extract numeric value from string like "200g", "1 medium", "2 tbsp"
                            const match = quantity.match(/(\d+(\.\d+)?)/);
                            if (match) {
                                return parseFloat(match[1]);
                            }
                        } else if (typeof quantity === 'number') {
                            return quantity;
                        }
                        
                        return 0;
                    };
                    
                    const num1 = getNumericValue(q1);
                    const num2 = getNumericValue(q2);
                    const total = num1 + num2;
                    
                    // Determine the unit
                    let unit = this.guessUnit(q1);
                    
                    // Format the result based on the unit
                    if (unit === 'kg' && total >= 1000) {
                        return `${(total / 1000).toFixed(1)} kg`;
                    } else if (unit === 'L' && total >= 1000) {
                        return `${(total / 1000).toFixed(1)} L`;
                    } else if (unit === 'g' && total >= 1000) {
                        return `${(total / 1000).toFixed(1)} kg`;
                    } else if (unit === 'ml' && total >= 1000) {
                        return `${(total / 1000).toFixed(1)} L`;
                    } else if (unit === 'pcs' && total >= 12) {
                        return `${Math.floor(total / 12)} dozen`;
                    } else {
                        return `${total} ${unit}`;
                    }
                },
                
                // Helper method to guess unit from quantity
                guessUnit(quantity) {
                    if (!quantity) return 'pcs';
                    
                    if (typeof quantity === 'string') {
                        // Check if quantity already includes a unit
                        const hasUnit = /\d+\s*(kg|g|ml|L|pcs|cup|tbsp|tsp|dozen|medium|large|small)/.test(quantity);
                        
                        if (hasUnit) {
                            // Extract unit from quantity string
                            const match = quantity.match(/\d+\s*(kg|g|ml|L|pcs|cup|tbsp|tsp|dozen|medium|large|small)/);
                            if (match) {
                                let unit = match[1];
                                // Convert descriptive units to standard units
                                if (unit === 'medium' || unit === 'large' || unit === 'small') {
                                    return 'pcs';
                                }
                                return unit;
                            }
                        }
                    }
                    
                    // Default case
                    return 'pcs';
                },
                
                // Helper method to estimate item price per unit
                estimateItemPrice(name, quantity, unit) {
                    const basePrice = {
                        'Onion': 40, 'Tomato': 35, 'Garlic': 160, 'Ginger': 100, 'Potato': 30, 'Spinach': 50,
                        'Paneer': 360, 'Chicken': 260, 'Rice': 60, 'Flour': 45, 'Oil': 140, 'Salt': 25, 'Sugar': 45,
                        'Milk': 60, 'Eggs': 7, 'Apple': 140, 'Banana': 45, 'Orange': 90, 'Grapes': 110,
                        'Cucumber': 40, 'Carrot': 50, 'Coriander': 120, 'Lemon': 80, 'Chilies': 90, 'Turmeric': 220,
                        'Cumin': 500, 'Mustard Seeds': 180, 'Curry Leaves': 150, 'Coconut Milk': 180, 'Yogurt': 90,
                        'Butter': 520, 'Cheese': 500, 'Bread': 45, 'Nuts': 700, 'Berries': 280, 'Oats': 160,
                        'Quinoa': 320, 'Lentils': 130, 'Beans': 80, 'Peas': 70, 'Corn': 60, 'Cauliflower': 50,
                        'Broccoli': 90, 'Capsicum': 80, 'Mushroom': 160, 'Fish': 280, 'Beef': 380, 'Pork': 340, 'Mutton': 700
                    };
                    
                    // Use base price per standard unit and adjust by quantity unit
                    const rawPrice = basePrice[name] || 80;
                    let unitPrice = rawPrice;
                    if (unit === 'g' || unit === 'ml') {
                        unitPrice = rawPrice / 100; // per 100g/ml price converted to per g/ml
                    } else if (unit === 'kg' || unit === 'L') {
                        unitPrice = rawPrice;
                    } else if (unit === 'tbsp') {
                        unitPrice = rawPrice / 4;
                    } else if (unit === 'tsp') {
                        unitPrice = rawPrice / 12;
                    } else if (unit === 'cup') {
                        unitPrice = rawPrice / 2;
                    } else if (unit === 'dozen') {
                        unitPrice = rawPrice / 12;
                    } else if (unit === 'pieces' || unit === 'piece' || unit === 'pcs') {
                        unitPrice = rawPrice;
                    }
                    
                    return parseFloat(unitPrice.toFixed(2));
                },
                
                estimateIngredientHealth(name) {
                    const n = String(name || '').toLowerCase();
                    const harmful = ['sugar', 'refined flour', 'maida', 'soda', 'artificial color', 'palm oil'];
                    const safe = ['spinach', 'broccoli', 'oats', 'lentils', 'quinoa', 'apple', 'carrot', 'beans'];
                    if (harmful.some(k => n.includes(k))) return 'harmful';
                    if (safe.some(k => n.includes(k))) return 'safe';
                    return 'moderate';
                },
                
                // Shopping List
                async loadShoppingLists() {
                    if (!this.token || this.userRole !== 'user') return;
                    
                    try {
                        // Simulate API call
                        await new Promise(resolve => setTimeout(resolve, 500));
                    } catch (error) {
                        console.error('Error loading shopping lists:', error);
                    }
                },
                
                viewShoppingListDetails(list) {
                    this.viewingShoppingList = list;
                    this.viewingShoppingList.total_cost = parseFloat(this.recalculateShoppingListCost(list));
                    this.showViewShoppingListModal = true;
                    
                    // Load available discounts for this shopping list
                    this.loadAvailableDiscounts();
                },
                
                async editShoppingList(list) {
                    this.showNotification('info', 'Read Only', 'Shopping list editing is disabled. Use select/deselect and quantity controls only.');
                },
                
                async deleteShoppingList(listId) {
                    if (!this.token || this.userRole !== 'user') return;
                    
                    if (!confirm('Are you sure you want to delete this shopping list?')) return;
                    
                    try {
                        // Simulate API call
                        await new Promise(resolve => setTimeout(resolve, 500));
                        
                        this.shoppingLists = this.shoppingLists.filter(list => list.id !== listId);
                        this.showNotification('success', 'Deleted', 'Shopping list deleted successfully');
                    } catch (error) {
                        console.error('Error deleting shopping list:', error);
                        this.showNotification('error', 'Error', 'An error occurred while deleting the shopping list');
                    }
                },
                
                // Redirect to online stores
                redirectToBlinkit() {
                    if (!this.viewingShoppingList) return;
                    
                    // Create a search query from the shopping list items
                    const items = this.viewingShoppingList.items.map(item => item.name).join(',');
                    const searchUrl = `https://blinkit.com/search?q=${encodeURIComponent(items)}`;
                    
                    // Open in new tab
                    window.open(searchUrl, '_blank');
                    
                    this.showNotification('info', 'Redirecting', 'Opening Blinkit in a new tab');
                },
                
                redirectToZepto() {
                    if (!this.viewingShoppingList) return;
                    
                    // Create a search query from the shopping list items
                    const items = this.viewingShoppingList.items.map(item => item.name).join(',');
                    const searchUrl = `https://www.zepto.in/search?q=${encodeURIComponent(items)}`;
                    
                    // Open in new tab
                    window.open(searchUrl, '_blank');
                    
                    this.showNotification('info', 'Redirecting', 'Opening Zepto in a new tab');
                },
                
                // Print shopping list
                printShoppingList() {
                    if (!this.viewingShoppingList) return;
                    
                    window.print();
                    
                    this.showNotification('info', 'Printing', 'Preparing shopping list for printing');
                },
                
                // Shopping List Helper Functions
                toggleAllShoppingItems(checked) {
                    if (!this.viewingShoppingList || !this.viewingShoppingList.items) return;
                    
                    this.viewingShoppingList.items.forEach(item => {
                        item.checked = checked;
                    });
                    
                    this.updateShoppingBill();
                },
                
                updateShoppingBill() {
                    // This function is called when items are checked/unchecked
                    // The bill calculation is done in the template using calculate functions
                },
                
                calculateItemPrice(item) {
                    if (!item.unit_price && !item.price) return '0.00';
                    const pricePerUnit = item.unit_price || item.price;
                    let quantity = 1;
                    if (typeof item.quantity === 'string') {
                        const match = item.quantity.match(/(\d+(\.\d+)?)/);
                        if (match) quantity = parseFloat(match[1]);
                    } else if (typeof item.quantity === 'number') {
                        quantity = item.quantity;
                    }
                    return (pricePerUnit * quantity).toFixed(2);
                },
                
                calculateSubtotal() {
                    if (!this.viewingShoppingList || !this.viewingShoppingList.items) return '0';
                    
                    return this.viewingShoppingList.items
                        .filter(item => item.checked)
                        .reduce((total, item) => {
                            return total + parseFloat(this.calculateItemPrice(item));
                        }, 0)
                        .toFixed(2);
                },

                recalculateShoppingListCost(list) {
                    if (!list || !list.items) return '0.00';
                    return list.items
                        .reduce((sum, item) => sum + parseFloat(this.calculateItemPrice(item) || '0'), 0)
                        .toFixed(2);
                },
                
                calculateDiscountAmount() {
                    if (!this.appliedDiscount) return '0';
                    
                    const subtotal = parseFloat(this.calculateSubtotal());
                    const percent = parseFloat(this.appliedDiscount.percentage || this.appliedDiscount.discount_value || 0);
                    const discountAmount = subtotal * (percent / 100);
                    
                    // Apply maximum discount limit if set
                    const maxDiscount = parseFloat(this.appliedDiscount.maxDiscount || this.appliedDiscount.max_discount || 0);
                    if (maxDiscount > 0) {
                        return Math.min(discountAmount, maxDiscount).toFixed(2);
                    }
                    
                    return discountAmount.toFixed(2);
                },
                
                calculateTax() {
                    const subtotal = parseFloat(this.calculateSubtotal());
                    const discountAmount = parseFloat(this.calculateDiscountAmount());
                    const taxableAmount = subtotal - discountAmount;
                    return (taxableAmount * 0.05).toFixed(2); // 5% tax
                },
                
                calculateTotal() {
                    const subtotal = parseFloat(this.calculateSubtotal());
                    const discountAmount = parseFloat(this.calculateDiscountAmount());
                    const tax = parseFloat(this.calculateTax());
                    return (subtotal - discountAmount + tax).toFixed(2);
                },
                
                formatQuantity(quantity, unit) {
                    // Parse quantity to get numeric value and unit
                    if (typeof quantity === 'string') {
                        // Check if quantity already includes a unit
                        const hasUnit = /\d+\s*(kg|g|ml|L|pcs|cup|tbsp|tsp|dozen|medium|large|small)/.test(quantity);
                        
                        if (hasUnit) {
                            // Quantity already has a unit, return as is
                            return quantity;
                        } else {
                            // Quantity doesn't have a unit, add the provided unit
                            const match = quantity.match(/(\d+(\.\d+)?)/);
                            const numValue = match ? parseFloat(match[1]) : 1;
                            
                            // Format based on unit type
                            if (unit === 'kg' || unit === 'L') {
                                return `${numValue} ${unit}`;
                            } else if (unit === 'pcs' || unit === 'dozen') {
                                return `${numValue} ${unit}`;
                            } else {
                                return `${numValue} ${unit}`;
                            }
                        }
                    }
                    
                    // Default case
                    return `${quantity} ${unit}`;
                },
                
                // Discount Management
                async loadDiscounts() {
                    if (!this.token || this.userRole !== 'admin') return;
                    
                    try {
                        const response = await fetch('/api/admin/discounts', {
                            headers: { 'Authorization': `Bearer ${this.token}` }
                        });
                        const data = await response.json();
                        if (!response.ok) throw new Error(data.message || 'Failed to load discounts');
                        this.discounts = data.discounts || [];
                    } catch (error) {
                        console.error('Error loading discounts:', error);
                        this.showNotification('error', 'Error', 'Failed to load discounts');
                    }
                },
                
                async loadAvailableDiscounts() {
                    if (!this.token || this.userRole !== 'user') return;
                    
                    try {
                        const response = await fetch('/api/discounts', {
                            headers: { 'Authorization': `Bearer ${this.token}` }
                        });
                        const data = await response.json();
                        if (!response.ok) throw new Error(data.message || 'Failed to load discounts');
                        this.availableDiscounts = data.discounts || [];
                    } catch (error) {
                        console.error('Error loading available discounts:', error);
                        this.availableDiscounts = [];
                    }
                },
                
                applyDiscount(discount) {
                    // Validate discount
                    if (!discount) {
                        this.showNotification('error', 'Invalid Discount', 'Please select a valid discount');
                        return;
                    }
                    
                    // Check expiry date
                    if (discount.expiry_date && new Date(discount.expiry_date) < new Date()) {
                        this.showNotification('error', 'Expired Discount', 'This discount has expired');
                        return;
                    }
                    
                    // Check minimum amount
                    const subtotal = parseFloat(this.calculateSubtotal());
                    const minAmount = parseFloat(discount.minAmount || discount.min_amount || 0);
                    if (minAmount && subtotal < minAmount) {
                        this.showNotification('error', 'Minimum Amount Required', `Minimum purchase amount of Rs ${minAmount} required`);
                        return;
                    }
                    
                    // Apply the discount
                    this.appliedDiscount = discount;
                    this.updateShoppingBill();
                    this.showNotification('success', 'Discount Applied', `${discount.title} has been applied to your shopping list`);
                },
                
                removeDiscount() {
                    this.appliedDiscount = null;
                    this.updateShoppingBill();
                    this.showNotification('info', 'Discount Removed', 'Discount has been removed from your shopping list');
                },
                
                // Nutrition
                async saveNutritionLog() {
                    if (!this.token || this.userRole !== 'user') return;
                    
                    this.savingNutritionLog = true;
                    
                    try {
                        // Simulate API call
                        await new Promise(resolve => setTimeout(resolve, 1000));
                        
                        // Create a new nutrition log
                        const logId = Math.floor(Math.random() * 1000);
                        const log = {
                            id: logId,
                            date: this.nutritionLogForm.date,
                            total_calories: parseInt(this.nutritionLogForm.calories),
                            total_protein: parseFloat(this.nutritionLogForm.protein),
                            total_carbs: parseFloat(this.nutritionLogForm.carbs),
                            total_fat: parseFloat(this.nutritionLogForm.fat),
                            water_intake: parseFloat(this.nutritionLogForm.waterIntake),
                            notes: this.nutritionLogForm.notes
                        };
                        
                        this.nutritionLogs.unshift(log);
                        
                        this.showNotification('success', 'Log Saved', 'Your nutrition log has been saved');
                        
                        // Reset form
                        this.nutritionLogForm = {
                            date: new Date().toISOString().split('T')[0],
                            calories: 0,
                            protein: 0,
                            carbs: 0,
                            fat: 0,
                            waterIntake: 0,
                            notes: ''
                        };
                        
                        // Reload nutrition analytics
                        this.loadNutritionAnalytics();
                    } catch (error) {
                        console.error('Error saving nutrition log:', error);
                        this.showNotification('error', 'Save Failed', 'An error occurred while saving the nutrition log');
                    } finally {
                        this.savingNutritionLog = false;
                    }
                },
                
                async loadNutritionLogs() {
                    if (!this.token || this.userRole !== 'user') return;
                    
                    try {
                        // Simulate API call
                        await new Promise(resolve => setTimeout(resolve, 500));
                        
                        // Generate some mock nutrition logs
                        if (this.nutritionLogs.length === 0) {
                            for (let i = 0; i < 7; i++) {
                                const date = new Date();
                                date.setDate(date.getDate() - i);
                                
                                this.nutritionLogs.push({
                                    id: Math.floor(Math.random() * 1000),
                                    date: date.toISOString().split('T')[0],
                                    total_calories: Math.floor(Math.random() * 500) + 1500,
                                    total_protein: (Math.random() * 50 + 50).toFixed(1),
                                    total_carbs: (Math.random() * 100 + 150).toFixed(1),
                                    total_fat: (Math.random() * 50 + 40).toFixed(1),
                                    water_intake: (Math.random() * 1.5 + 1.5).toFixed(1)
                                });
                            }
                        }
                    } catch (error) {
                        console.error('Error loading nutrition logs:', error);
                    }
                },
                
                async loadNutritionAnalytics() {
                    if (!this.token || this.userRole !== 'user') return;
                    
                    try {
                        // Calculate averages
                        if (this.nutritionLogs.length > 0) {
                            const totals = this.nutritionLogs.reduce((acc, log) => {
                                acc.calories += log.total_calories || 0;
                                acc.protein += parseFloat(log.total_protein) || 0;
                                acc.carbs += parseFloat(log.total_carbs) || 0;
                                acc.fat += parseFloat(log.total_fat) || 0;
                                acc.water += parseFloat(log.water_intake) || 0;
                                return acc;
                            }, { calories: 0, protein: 0, carbs: 0, fat: 0, water: 0 });
                            
                            const count = this.nutritionLogs.length;
                            this.nutritionAverages = {
                                calories: Math.round(totals.calories / count),
                                protein: (totals.protein / count).toFixed(1),
                                carbs: (totals.carbs / count).toFixed(1),
                                fat: (totals.fat / count).toFixed(1),
                                water: (totals.water / count).toFixed(1)
                            };
                            
                            // Update charts
                            this.updateNutritionCharts();
                        }
                    } catch (error) {
                        console.error('Error loading nutrition analytics:', error);
                    }
                },
                
                initNutritionCharts() {
                    // Initialize macros chart
                    const macrosCtx = document.getElementById('macrosChart');
                    if (macrosCtx && !this.macrosChart) {
                        this.macrosChart = new Chart(macrosCtx, {
                            type: 'pie',
                            data: {
                                labels: ['Protein', 'Carbs', 'Fat'],
                                datasets: [{
                                    data: [30, 50, 20],
                                    backgroundColor: [
                                        'rgba(54, 162, 235, 0.8)',
                                        'rgba(255, 206, 86, 0.8)',
                                        'rgba(255, 99, 132, 0.8)'
                                    ],
                                    borderWidth: 1
                                }]
                            },
                            options: {
                                responsive: true,
                                maintainAspectRatio: false,
                                plugins: {
                                    legend: {
                                        position: 'bottom',
                                    }
                                }
                            }
                        });
                    }
                    
                    // Initialize calories chart
                    const caloriesCtx = document.getElementById('caloriesChart');
                    if (caloriesCtx && !this.caloriesChart) {
                        this.caloriesChart = new Chart(caloriesCtx, {
                            type: 'line',
                            data: {
                                labels: [],
                                datasets: [{
                                    label: 'Calories',
                                    data: [],
                                    borderColor: 'rgba(75, 192, 192, 1)',
                                    backgroundColor: 'rgba(75, 192, 192, 0.2)',
                                    tension: 0.1
                                }]
                            },
                            options: {
                                responsive: true,
                                maintainAspectRatio: false,
                                scales: {
                                    y: {
                                        beginAtZero: true
                                    }
                                }
                            }
                        });
                    }
                },
                
                updateNutritionCharts() {
                    // Update macros chart
                    if (this.macrosChart && this.nutritionAverages) {
                        const proteinCal = parseFloat(this.nutritionAverages.protein) * 4;
                        const carbsCal = parseFloat(this.nutritionAverages.carbs) * 4;
                        const fatCal = parseFloat(this.nutritionAverages.fat) * 9;
                        const total = proteinCal + carbsCal + fatCal;
                        
                        this.macrosChart.data.datasets[0].data = [
                            Math.round(proteinCal / total * 100),
                            Math.round(carbsCal / total * 100),
                            Math.round(fatCal / total * 100)
                        ];
                        this.macrosChart.update();
                    }
                    
                    // Update calories chart
                    if (this.caloriesChart && this.nutritionLogs.length > 0) {
                        const sortedLogs = [...this.nutritionLogs].sort((a, b) => new Date(a.date) - new Date(b.date));
                        const last7Logs = sortedLogs.slice(-7);
                        
                        this.caloriesChart.data.labels = last7Logs.map(log => {
                            const date = new Date(log.date);
                            return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
                        });
                        this.caloriesChart.data.datasets[0].data = last7Logs.map(log => log.total_calories);
                        this.caloriesChart.update();
                    }
                },
                
                editNutritionLog(logId) {
                    // For simplicity, we'll just load the log data into the form
                    const log = this.nutritionLogs.find(l => l.id === logId);
                    if (log) {
                        this.nutritionLogForm = {
                            date: log.date,
                            calories: log.total_calories || 0,
                            protein: log.total_protein || 0,
                            carbs: log.total_carbs || 0,
                            fat: log.total_fat || 0,
                            waterIntake: log.water_intake || 0,
                            notes: log.notes || ''
                        };
                    }
                },
                
                async deleteNutritionLog(logId) {
                    if (!this.token || this.userRole !== 'user') return;
                    
                    if (!confirm('Are you sure you want to delete this nutrition log?')) return;
                    
                    try {
                        // Simulate API call
                        await new Promise(resolve => setTimeout(resolve, 500));
                        
                        this.nutritionLogs = this.nutritionLogs.filter(log => log.id !== logId);
                        this.showNotification('success', 'Deleted', 'Nutrition log deleted successfully');
                        
                        // Reload analytics
                        this.loadNutritionAnalytics();
                    } catch (error) {
                        console.error('Error deleting nutrition log:', error);
                        this.showNotification('error', 'Error', 'An error occurred while deleting the nutrition log');
                    }
                },
                
                // Recommendations
                loadRecommendations() {
                    // Load recommendations from our database
                    this.recommendations.recipes = [...this.recipeDatabase];
                    this.recommendations.products = [...this.productDatabase];
                },
                
                setRecommendationFilter(filter) {
                    this.recommendationFilter = filter;
                },
                
                get filteredRecipes() {
                    if (this.recommendationFilter === 'all') {
                        return this.recommendations.recipes.slice(0, 5);
                    }
                    return this.recommendations.recipes
                        .filter(recipe => recipe.diet_type === this.recommendationFilter)
                        .slice(0, 5);
                },
                
                get filteredProducts() {
                    if (this.recommendationFilter === 'all') {
                        return this.recommendations.products.slice(0, 5);
                    }
                    return this.recommendations.products
                        .filter(product => product.diet_type === this.recommendationFilter)
                        .slice(0, 5);
                },

                get currentHealthQuote() {
                    if (!this.healthQuotes || this.healthQuotes.length === 0) return null;
                    return this.healthQuotes[this.currentQuoteIndex % this.healthQuotes.length];
                },

                async loadHealthQuotes() {
                    try {
                        const response = await fetch('/api/health-quotes');
                        const data = await response.json();
                        if (response.ok && Array.isArray(data.quotes) && data.quotes.length > 0) {
                            this.healthQuotes = data.quotes;
                            this.currentQuoteIndex = 0;
                            this.startQuoteRotation();
                        } else {
                            this.healthQuotes = [
                                { quote: 'A healthy outside starts from the inside.', author: 'Robert Urich' },
                                { quote: 'The first wealth is health.', author: 'Ralph Waldo Emerson' }
                            ];
                            this.currentQuoteIndex = 0;
                            this.startQuoteRotation();
                        }
                    } catch (error) {
                        console.error('Error loading health quotes:', error);
                        this.healthQuotes = [
                            { quote: 'Let food be thy medicine and medicine be thy food.', author: 'Hippocrates' }
                        ];
                    }
                },

                startQuoteRotation() {
                    if (this.quoteRotationTimer) {
                        clearInterval(this.quoteRotationTimer);
                    }
                    this.quoteRotationTimer = setInterval(() => {
                        if (this.healthQuotes.length > 1) {
                            this.currentQuoteIndex = (this.currentQuoteIndex + 1) % this.healthQuotes.length;
                        }
                    }, 8000);
                },
                
                // Admin Functions
                async loadAdminStats() {
                    if (!this.token || this.userRole !== 'admin') return;
                    
                    try {
                        // Simulate API call
                        await new Promise(resolve => setTimeout(resolve, 500));
                        
                        // Mock admin stats
                        this.adminStats = {
                            users: {
                                total: 1250,
                                verified: 980,
                                admin: 5
                            },
                            recipes: {
                                total: 320,
                                veg: 210,
                                non_veg: 110
                            },
                            products: {
                                total: 1850,
                                avg_health_score: 72
                            }
                        };
                        
                        // Mock admin activities
                        this.adminRecentActivities = [
                            {
                                id: 1,
                                description: 'Added new product: Organic Quinoa',
                                time: '1 hour ago'
                            },
                            {
                                id: 2,
                                description: 'Updated recipe: Mediterranean Pasta',
                                time: '3 hours ago'
                            },
                            {
                                id: 3,
                                description: 'Deleted user: spam_user123',
                                time: 'Yesterday'
                            }
                        ];
                    } catch (error) {
                        console.error('Error loading admin stats:', error);
                    }
                },
                
                async loadAdminUsers() {
                    if (!this.token || this.userRole !== 'admin') return;
                    
                    try {
                        const users = [];
                        let page = 1;
                        let hasNext = true;
                        while (hasNext) {
                            const response = await fetch(`/api/admin/users?page=${page}&per_page=100`, {
                                headers: { 'Authorization': `Bearer ${this.token}` }
                            });
                            const data = await response.json();
                            if (!response.ok) throw new Error(data.message || 'Failed to load users');
                            users.push(...(data.users || []).map((u) => ({
                                ...u,
                                role: u.is_admin ? 'admin' : 'user'
                            })));
                            hasNext = Boolean(data.pagination && data.pagination.has_next);
                            page += 1;
                        }
                        this.adminUsers = users;
                        this.filteredAdminUsers = [...users];
                    } catch (error) {
                        console.error('Error loading admin users:', error);
                        this.showNotification('error', 'Error', 'Failed to load users');
                    }
                },
                
                async loadUserMealPlans() {
                    if (!this.token || this.userRole !== 'admin' || !this.selectedMealPlanUser) return;
                    
                    try {
                        this.loading = true;
                        
                        const response = await fetch(`/api/admin/users/${this.selectedMealPlanUser}/meal-plans`, {
                            headers: { 'Authorization': `Bearer ${this.token}` }
                        });
                        
                        const data = await response.json();
                        
                        if (response.ok) {
                            this.userMealPlans = data.meal_plans || [];
                        } else {
                            this.showNotification('error', 'Error', data.message || 'Failed to load meal plans');
                        }
                    } catch (error) {
                        console.error('Error loading user meal plans:', error);
                        this.showNotification('error', 'Error', 'Failed to load meal plans');
                    } finally {
                        this.loading = false;
                    }
                },
                
                getUserName(userId) {
                    const user = this.adminUsers.find(u => u.id == userId);
                    return user ? user.username : 'Unknown User';
                },
                
                async viewMealPlanIngredients(plan) {
                    try {
                        this.loading = true;
                        
                        const response = await fetch(`/api/admin/users/${this.selectedMealPlanUser}/meal-plans/${plan.id}`, {
                            headers: { 'Authorization': `Bearer ${this.token}` }
                        });
                        
                        const data = await response.json();
                        
                        if (response.ok) {
                            this.viewingMealPlanIngredients = {
                                plan: data.meal_plan,
                                ingredients: data.all_ingredients || []
                            };
                            
                            // Show ingredients in a modal or alert
                            const ingredientsList = data.all_ingredients.map(ing => 
                                `${ing.name}: ${ing.quantity} ${ing.unit || 'pieces'}`
                            ).join('\n');
                            
                            alert(`Ingredients for "${plan.name}":\n\n${ingredientsList}`);
                        } else {
                            this.showNotification('error', 'Error', data.message || 'Failed to load ingredients');
                        }
                    } catch (error) {
                        console.error('Error loading meal plan ingredients:', error);
                        this.showNotification('error', 'Error', 'Failed to load ingredients');
                    } finally {
                        this.loading = false;
                    }
                },
                
                async addMealPlanToInventory(planOrId, userId = null) {
                    const isObjectInput = typeof planOrId === 'object' && planOrId !== null;
                    const planId = isObjectInput ? planOrId.id : planOrId;
                    const selectedUserId = userId || this.selectedMealPlanUser;
                    const planName = isObjectInput ? planOrId.name : 'this meal plan';

                    if (!planId || !selectedUserId) {
                        this.showNotification('error', 'Error', 'Please select a user and meal plan first');
                        return;
                    }
                    if (!confirm(`Add all ingredients from "${planName}" to the user's inventory?`)) return;
                    
                    try {
                        this.loading = true;
                        
                        const response = await fetch(`/api/admin/users/${selectedUserId}/meal-plans/${planId}/add-to-inventory`, {
                            method: 'POST',
                            headers: { 
                                'Authorization': `Bearer ${this.token}`,
                                'Content-Type': 'application/json'
                            },
                            body: JSON.stringify({
                                send_alerts: true,
                                alert_types: ['restock', 'freshness']
                            })
                        });
                        
                        const data = await response.json();
                        
                        if (response.ok) {
                            const addedCount = data.added_count || data.items_added || 0;
                            this.showNotification('success', 'Success', `Added ${addedCount} ingredients to inventory`);
                            
                            // Refresh the user's inventory data if we're viewing it
                            if (this.currentSection === 'adminInventory' && this.selectedUserInventory && this.selectedUserInventory.user && Number(this.selectedUserInventory.user.id) === Number(selectedUserId)) {
                                this.viewUserInventory(Number(selectedUserId));
                            }
                        } else {
                            this.showNotification('error', 'Error', data.message || 'Failed to add ingredients to inventory');
                        }
                    } catch (error) {
                        console.error('Error adding meal plan to inventory:', error);
                        this.showNotification('error', 'Error', 'Failed to add ingredients to inventory');
                    } finally {
                        this.loading = false;
                    }
                },

                async loadAdminRecipes() {
                    if (!this.token || this.userRole !== 'admin') return;
                    
                    try {
                        // Load recipes from our database
                        this.adminRecipes = [...this.recipeDatabase];
                    } catch (error) {
                        console.error('Error loading admin recipes:', error);
                    }
                },
                
                async loadAdminProducts() {
                    if (!this.token || this.userRole !== 'admin') return;
                    
                    try {
                        const products = [];
                        let page = 1;
                        let hasNext = true;
                        while (hasNext) {
                            const response = await fetch(`/api/admin/products?page=${page}&per_page=100`, {
                                headers: { 'Authorization': `Bearer ${this.token}` }
                            });
                            const data = await response.json();
                            if (!response.ok) throw new Error(data.message || 'Failed to load products');
                            products.push(...(data.products || []));
                            hasNext = Boolean(data.pagination && data.pagination.has_next);
                            page += 1;
                        }
                        this.adminProducts = products;
                        this.productDatabase = [...products];
                        this.filteredAdminProducts = [...products];
                    } catch (error) {
                        console.error('Error loading admin products:', error);
                        this.showNotification('error', 'Error', 'Failed to load products');
                    }
                },

                async editUserMealPlan(plan) {
                    if (!this.token || !this.selectedMealPlanUser || !plan) return;
                    const nextName = prompt('Edit meal plan name:', plan.name || '');
                    if (nextName === null) return;
                    try {
                        const response = await fetch(`/api/admin/users/${this.selectedMealPlanUser}/meal-plans/${plan.id}`, {
                            method: 'PUT',
                            headers: {
                                'Content-Type': 'application/json',
                                'Authorization': `Bearer ${this.token}`
                            },
                            body: JSON.stringify({ name: nextName.trim() || plan.name })
                        });
                        const data = await response.json();
                        if (!response.ok) {
                            throw new Error(data.message || 'Failed to update meal plan');
                        }
                        const index = this.userMealPlans.findIndex((p) => Number(p.id) === Number(plan.id));
                        if (index !== -1 && data.meal_plan) {
                            this.userMealPlans[index] = data.meal_plan;
                        }
                        this.showNotification('success', 'Updated', 'Meal plan updated successfully');
                    } catch (error) {
                        console.error('Error editing meal plan:', error);
                        this.showNotification('error', 'Update Failed', error.message || 'Could not update meal plan');
                    }
                },

                async editUserMealPlanMeals(plan) {
                    if (!this.token || !this.selectedMealPlanUser || !plan) return;
                    try {
                        const response = await fetch(`/api/admin/users/${this.selectedMealPlanUser}/meal-plans/${plan.id}`, {
                            headers: { 'Authorization': `Bearer ${this.token}` }
                        });
                        const data = await response.json();
                        if (!response.ok || !data.meal_plan) throw new Error(data.message || 'Failed to load meal plan');

                        const currentMeals = JSON.stringify(data.meal_plan.meals || {}, null, 2);
                        const edited = prompt('Edit meal plan meals JSON:', currentMeals);
                        if (edited === null) return;

                        const parsed = JSON.parse(edited);
                        const saveResponse = await fetch(`/api/admin/users/${this.selectedMealPlanUser}/meal-plans/${plan.id}`, {
                            method: 'PUT',
                            headers: {
                                'Content-Type': 'application/json',
                                'Authorization': `Bearer ${this.token}`
                            },
                            body: JSON.stringify({ meals: parsed })
                        });
                        const saveData = await saveResponse.json();
                        if (!saveResponse.ok) throw new Error(saveData.message || 'Failed to save meal plan meals');

                        const idx = this.userMealPlans.findIndex((p) => Number(p.id) === Number(plan.id));
                        if (idx !== -1 && saveData.meal_plan) this.userMealPlans[idx] = saveData.meal_plan;
                        this.showNotification('success', 'Updated', 'Meal combinations updated successfully');
                    } catch (error) {
                        console.error('Error editing meal plan meals:', error);
                        this.showNotification('error', 'Update Failed', error.message || 'Could not update meal combinations');
                    }
                },
                
                // Product Management
                openAddProductModal(defaults = {}) {
                    this.editingProduct = false;
                    this.editingProductId = null;
                    this.resetProductForm();
                    this.productForm = { ...this.productForm, sub_category: 'General', ...defaults };
                    if (!this.productForm.ingredients || this.productForm.ingredients.length === 0) {
                        this.addNewIngredient();
                    }
                    this.showAddProductModal = true;
                },
                
                async addProduct() {
                    if (!this.token || this.userRole !== 'admin') return;
                    
                    this.addProductLoading = true;
                    
                    try {
                        if (!this.productForm.name || !this.productForm.brand || !this.productForm.barcode || !this.productForm.category || !this.productForm.sub_category || !this.productForm.description) {
                            this.showNotification('error', 'Validation Failed', 'Please fill all required product fields');
                            return;
                        }
                        const numericFields = ['calories', 'protein', 'carbs', 'fat', 'sugar', 'fiber', 'sodium'];
                        for (const field of numericFields) {
                            const value = Number(this.productForm.nutritionInfo[field]);
                            if (!Number.isFinite(value) || value < 0) {
                                this.showNotification('error', 'Validation Failed', `${field} must be a valid non-negative number`);
                                return;
                            }
                        }
                        if (this.productForm.ingredients.some(i => !i.name || !i.name.trim())) {
                            this.showNotification('error', 'Validation Failed', 'Each ingredient row needs a name');
                            return;
                        }
                        
                        if (this.productForm.ingredients.some(i => !['safe', 'moderate', 'harmful'].includes(i.safety_level))) {
                            this.showNotification('error', 'Validation Failed', 'Each ingredient must have a valid color code');
                            return;
                        }
                        const ingredientNames = this.productForm.ingredients.map(i => i.name.trim().toLowerCase());
                        if (new Set(ingredientNames).size !== ingredientNames.length) {
                            this.showNotification('error', 'Validation Failed', 'Duplicate ingredient entries are not allowed');
                            return;
                        }
                        
                        const payload = {
                            name: this.productForm.name,
                            brand: this.productForm.brand,
                            category: `${this.productForm.category}${this.productForm.sub_category ? ' > ' + this.productForm.sub_category : ''}`,
                            barcode: this.productForm.barcode,
                            price: parseFloat(this.productForm.price) || 0,
                            description: this.productForm.description,
                            nutrition_info: this.productForm.nutritionInfo,
                            ingredients: this.productForm.ingredients.map(i => ({ name: i.name.trim(), safety_level: i.safety_level })),
                            tags: this.productForm.health_tags.filter(Boolean),
                            allergy_info: this.productForm.allergens.filter(Boolean),
                            processed_level: this.productForm.processed_level,
                            health_insights: this.productForm.health_insights.filter(Boolean),
                            serving_size: this.productForm.serving_size,
                            serving_size_unit: this.productForm.serving_size_unit,
                            shelf_life: this.productForm.shelf_life || '',
                            healthier_alternatives: this.serializeAlternativesForApi(this.productForm.healthier_alternatives),
                            image_url: this.productForm.image_url || ''
                        };
                        
                        const response = await fetch('/api/admin/products', {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json',
                                'Authorization': `Bearer ${this.token}`
                            },
                            body: JSON.stringify(payload)
                        });
                        
                        const data = await response.json();
                        
                        if (response.ok) {
                            this.adminProducts.unshift(data.product);
                            this.productDatabase.unshift(data.product);
                            this.filteredAdminProducts.unshift(data.product);
                            this.showAddProductModal = false;
                            this.showNotification('success', 'Product Added', 'Product has been added successfully');
                            this.resetProductForm();
                        } else {
                            this.showNotification('error', 'Add Failed', data.message || 'Could not add product');
                        }
                    } catch (error) {
                        console.error('Error adding product:', error);
                        this.showNotification('error', 'Add Failed', 'An error occurred while adding the product');
                    } finally {
                        this.addProductLoading = false;
                    }
                },
                
                async updateProduct() {
                    if (!this.token || this.userRole !== 'admin' || !this.editingProductId) return;
                    
                    this.addProductLoading = true;
                    
                    try {
                        if (!this.productForm.name || !this.productForm.brand || !this.productForm.barcode || !this.productForm.category || !this.productForm.sub_category || !this.productForm.description) {
                            this.showNotification('error', 'Validation Failed', 'Please fill all required product fields');
                            return;
                        }
                        const numericFields = ['calories', 'protein', 'carbs', 'fat', 'sugar', 'fiber', 'sodium'];
                        for (const field of numericFields) {
                            const value = Number(this.productForm.nutritionInfo[field]);
                            if (!Number.isFinite(value) || value < 0) {
                                this.showNotification('error', 'Validation Failed', `${field} must be a valid non-negative number`);
                                return;
                            }
                        }
                        if (this.productForm.ingredients.some(i => !i.name || !i.name.trim())) {
                            this.showNotification('error', 'Validation Failed', 'Each ingredient row needs a name');
                            return;
                        }
                        
                        const payload = {
                            name: this.productForm.name,
                            brand: this.productForm.brand,
                            category: `${this.productForm.category}${this.productForm.sub_category ? ' > ' + this.productForm.sub_category : ''}`,
                            barcode: this.productForm.barcode,
                            price: parseFloat(this.productForm.price) || 0,
                            description: this.productForm.description,
                            nutrition_info: this.productForm.nutritionInfo,
                            ingredients: this.productForm.ingredients.map(i => ({ name: i.name.trim(), safety_level: i.safety_level })),
                            tags: this.productForm.health_tags.filter(Boolean),
                            allergy_info: this.productForm.allergens.filter(Boolean),
                            processed_level: this.productForm.processed_level,
                            serving_size: this.productForm.serving_size,
                            serving_size_unit: this.productForm.serving_size_unit,
                            shelf_life: this.productForm.shelf_life || '',
                            healthier_alternatives: this.serializeAlternativesForApi(this.productForm.healthier_alternatives),
                            image_url: this.productForm.image_url || ''
                        };
                        
                        const response = await fetch(`/api/admin/products/${this.editingProductId}`, {
                            method: 'PUT',
                            headers: {
                                'Content-Type': 'application/json',
                                'Authorization': `Bearer ${this.token}`
                            },
                            body: JSON.stringify(payload)
                        });
                        
                        const data = await response.json();
                        if (!response.ok) {
                            this.showNotification('error', 'Update Failed', data.message || 'Failed to update product');
                            return;
                        }
                        
                        const updatedProduct = data.product;
                        const adminIndex = this.adminProducts.findIndex(p => p.id === this.editingProductId);
                        const dbIndex = this.productDatabase.findIndex(p => p.id === this.editingProductId);
                        const filteredIndex = this.filteredAdminProducts.findIndex(p => p.id === this.editingProductId);
                        
                        if (adminIndex !== -1) {
                            this.adminProducts[adminIndex] = updatedProduct;
                        }
                        if (dbIndex !== -1) {
                            this.productDatabase[dbIndex] = updatedProduct;
                        }
                        if (filteredIndex !== -1) {
                            this.filteredAdminProducts[filteredIndex] = updatedProduct;
                        }
                        
                        this.showAddProductModal = false;
                        this.showNotification('success', 'Product Updated', 'Product has been updated successfully');
                        this.resetProductForm();
                    } catch (error) {
                        console.error('Error updating product:', error);
                        this.showNotification('error', 'Update Failed', 'An error occurred while updating the product');
                    } finally {
                        this.addProductLoading = false;
                    }
                },
                
                async deleteProduct(productId) {
                    if (!this.token || this.userRole !== 'admin') return;
                    
                    if (!confirm('Are you sure you want to delete this product?')) return;
                    
                    try {
                        const response = await fetch(`/api/admin/products/${productId}`, {
                            method: 'DELETE',
                            headers: {
                                'Content-Type': 'application/json',
                                'Authorization': `Bearer ${this.token}`
                            }
                        });

                        const data = await response.json();
                        if (!response.ok) {
                            this.showNotification('error', 'Delete Failed', data.message || 'Failed to delete product');
                            return;
                        }

                        this.adminProducts = this.adminProducts.filter(p => p.id !== productId);
                        this.productDatabase = this.productDatabase.filter(p => p.id !== productId);
                        this.filteredAdminProducts = this.filteredAdminProducts.filter(p => p.id !== productId);
                        this.showNotification('success', 'Product Deleted', data.message || 'Product has been deleted successfully');
                    } catch (error) {
                        console.error('Error deleting product:', error);
                        this.showNotification('error', 'Delete Failed', 'An error occurred while deleting the product');
                    }
                },
                
                viewProductDetails(product) {
                    if (!product) return;
                    this.viewingProduct = {
                        nutrition_info: {},
                        ingredients: [],
                        ...product
                    };
                    this.showViewProductModal = true;
                },
                
                editProduct(product) {
                    this.editingProduct = true;
                    this.editingProductId = product.id;
                    
                    // Populate the form with product data
                    this.productForm = {
                        name: product.name,
                        brand: product.brand,
                        category: product.category && product.category.includes('>') ? product.category.split('>')[0].trim() : (product.category || ''),
                        sub_category: product.category && product.category.includes('>') ? product.category.split('>')[1].trim() : '',
                        barcode: product.barcode,
                        price: product.price,
                        quantity: product.quantity,
                        unit: product.unit,
                        serving_size: product.serving_size || '100',
                        serving_size_unit: product.serving_size_unit || 'g',
                        description: product.description,
                        nutritionInfo: {
                            calories: product.nutrition_info?.calories || 0,
                            protein: product.nutrition_info?.protein || 0,
                            carbs: product.nutrition_info?.carbs || 0,
                            fat: product.nutrition_info?.fat || 0,
                            sugar: product.nutrition_info?.sugar || product.nutrition_info?.sugars || 0,
                            fiber: product.nutrition_info?.fiber || 0,
                            sodium: product.nutrition_info?.sodium || 0
                        },
                        ingredients: (product.ingredients || []).map((ing, idx) => {
                            const level = (ing.safety_level || ing.level || '').toLowerCase();
                            return {
                                id: ing.id || idx + 1,
                                name: ing.name || '',
                                safety_level: ['safe', 'moderate', 'harmful'].includes(level) ? level : (level === 'caution' || level === 'avoid' || level === 'limit' ? 'harmful' : 'safe')
                            };
                        }),
                        allergens: product.allergy_info ? [...product.allergy_info] : [],
                        health_tags: product.tags ? [...product.tags] : [],
                        processed_level: product.processed_level || 1,
                        health_insights: product.health_insights ? [...product.health_insights] : [],
                        shelf_life: product.shelf_life || '',
                        healthier_alternatives: this.normalizeAlternativesForForm(product.healthier_alternatives || []),
                        image_url: product.image_url || ''
                    };
                    
                    this.showAddProductModal = true;
                },
                
                closeProductModal() {
                    this.showAddProductModal = false;
                    this.editingProduct = false;
                    this.editingProductId = null;
                    this.resetProductForm();
                },
                
                resetProductForm() {
                    this.productForm = {
                        name: '',
                        brand: '',
                        category: '',
                        sub_category: '',
                        barcode: '',
                        price: 0,
                        quantity: 0,
                        unit: 'g',
                        serving_size: '100',
                        serving_size_unit: 'g',
                        description: '',
                        nutritionInfo: {
                            calories: 0,
                            protein: 0,
                            carbs: 0,
                            fat: 0,
                            sugar: 0,
                            fiber: 0,
                            sodium: 0
                        },
                        ingredients: [],
                        allergens: [],
                        health_tags: [],
                        processed_level: 1,
                        health_insights: [],
                        shelf_life: '',
                        healthier_alternatives: [],
                        image_url: ''
                    };
                    this.addNewIngredient();
                },
                
                // Recipe Management
                openAddRecipeModal() {
                    this.editingRecipe = false;
                    this.editingRecipeId = null;
                    this.resetRecipeForm();
                    this.showAddRecipeModal = true;
                },
                
                async addRecipe() {
                    if (!this.token || this.userRole !== 'admin') return;
                    
                    this.addRecipeLoading = true;
                    
                    try {
                        // Simulate API call
                        await new Promise(resolve => setTimeout(resolve, 1000));
                        
                        // Create a new recipe
                        const recipe = {
                            id: Math.floor(Math.random() * 1000),
                            name: this.recipeForm.name,
                            description: this.recipeForm.description,
                            image_url: this.recipeForm.image_url || '',
                            prep_time: parseInt(this.recipeForm.prepTime),
                            cook_time: parseInt(this.recipeForm.cookTime),
                            servings: parseInt(this.recipeForm.servings),
                            difficulty: this.recipeForm.difficulty,
                            cuisine: this.recipeForm.cuisine,
                            meal_type: this.recipeForm.mealType,
                            diet_type: this.recipeForm.dietType,
                            cost: parseFloat(this.recipeForm.cost),
                            ingredients: this.recipeForm.ingredients,
                            instructions: this.recipeForm.instructions,
                            nutrition_info: { 
                                calories: parseInt(this.recipeForm.nutritionInfo.calories),
                                protein: parseFloat(this.recipeForm.nutritionInfo.protein),
                                carbs: parseFloat(this.recipeForm.nutritionInfo.carbs),
                                fat: parseFloat(this.recipeForm.nutritionInfo.fat)
                            }
                        };
                        
                        this.adminRecipes.unshift(recipe);
                        this.recipeDatabase.unshift(recipe);
                        this.showAddRecipeModal = false;
                        this.showNotification('success', 'Recipe Added', 'Recipe has been added successfully');
                        
                        // Reset form
                        this.resetRecipeForm();
                    } catch (error) {
                        console.error('Error adding recipe:', error);
                        this.showNotification('error', 'Add Failed', 'An error occurred while adding the recipe');
                    } finally {
                        this.addRecipeLoading = false;
                    }
                },
                
                async updateRecipe() {
                    if (!this.token || this.userRole !== 'admin' || !this.editingRecipeId) return;
                    
                    this.addRecipeLoading = true;
                    
                    try {
                        // Simulate API call
                        await new Promise(resolve => setTimeout(resolve, 1000));
                        
                        // Find the recipe in the arrays
                        const adminIndex = this.adminRecipes.findIndex(r => r.id === this.editingRecipeId);
                        const dbIndex = this.recipeDatabase.findIndex(r => r.id === this.editingRecipeId);
                        
                        if (adminIndex !== -1) {
                            // Update recipe in admin array
                            this.adminRecipes[adminIndex] = {
                                ...this.adminRecipes[adminIndex],
                                name: this.recipeForm.name,
                                description: this.recipeForm.description,
                                image_url: this.recipeForm.image_url || '',
                                prep_time: parseInt(this.recipeForm.prepTime),
                                cook_time: parseInt(this.recipeForm.cookTime),
                                servings: parseInt(this.recipeForm.servings),
                                difficulty: this.recipeForm.difficulty,
                                cuisine: this.recipeForm.cuisine,
                                meal_type: this.recipeForm.mealType,
                                diet_type: this.recipeForm.dietType,
                                cost: parseFloat(this.recipeForm.cost),
                                ingredients: this.recipeForm.ingredients,
                                instructions: this.recipeForm.instructions,
                                nutrition_info: { 
                                    calories: parseInt(this.recipeForm.nutritionInfo.calories),
                                    protein: parseFloat(this.recipeForm.nutritionInfo.protein),
                                    carbs: parseFloat(this.recipeForm.nutritionInfo.carbs),
                                    fat: parseFloat(this.recipeForm.nutritionInfo.fat)
                                }
                            };
                            
                            // Update recipe in database array
                            if (dbIndex !== -1) {
                                this.recipeDatabase[dbIndex] = { ...this.adminRecipes[adminIndex] };
                            }
                            
                            this.showAddRecipeModal = false;
                            this.showNotification('success', 'Recipe Updated', 'Recipe has been updated successfully');
                            
                            // Reset form
                            this.resetRecipeForm();
                        } else {
                            this.showNotification('error', 'Update Failed', 'Recipe not found');
                        }
                    } catch (error) {
                        console.error('Error updating recipe:', error);
                        this.showNotification('error', 'Update Failed', 'An error occurred while updating the recipe');
                    } finally {
                        this.addRecipeLoading = false;
                    }
                },
                
                async deleteRecipe(recipeId) {
                    if (!this.token || this.userRole !== 'admin') return;
                    
                    if (!confirm('Are you sure you want to delete this recipe?')) return;
                    
                    try {
                        // Simulate API call
                        await new Promise(resolve => setTimeout(resolve, 500));
                        
                        this.adminRecipes = this.adminRecipes.filter(r => r.id !== recipeId);
                        this.recipeDatabase = this.recipeDatabase.filter(r => r.id !== recipeId);
                        this.showNotification('success', 'Recipe Deleted', 'Recipe has been deleted successfully');
                    } catch (error) {
                        console.error('Error deleting recipe:', error);
                        this.showNotification('error', 'Delete Failed', 'An error occurred while deleting the recipe');
                    }
                },
                
                viewRecipeDetails(recipe) {
                    this.viewingRecipe = recipe;
                    this.showViewRecipeModal = true;
                },
                
                editRecipe(recipe) {
                    this.editingRecipe = true;
                    this.editingRecipeId = recipe.id;
                    
                    // Populate the form with recipe data
                    this.recipeForm = {
                        name: recipe.name,
                        description: recipe.description,
                        image_url: recipe.image_url || '',
                        prepTime: recipe.prep_time,
                        cookTime: recipe.cook_time,
                        servings: recipe.servings,
                        difficulty: recipe.difficulty,
                        cuisine: recipe.cuisine,
                        mealType: recipe.meal_type,
                        dietType: recipe.diet_type,
                        cost: recipe.cost,
                        ingredients: recipe.ingredients ? [...recipe.ingredients] : [],
                        instructions: recipe.instructions ? [...recipe.instructions] : [],
                        nutritionInfo: {
                            calories: recipe.nutrition_info.calories,
                            protein: recipe.nutrition_info.protein,
                            carbs: recipe.nutrition_info.carbs,
                            fat: recipe.nutrition_info.fat
                        }
                    };
                    
                    this.showAddRecipeModal = true;
                },
                
                closeRecipeModal() {
                    this.showAddRecipeModal = false;
                    this.editingRecipe = false;
                    this.editingRecipeId = null;
                    this.resetRecipeForm();
                },
                
                resetRecipeForm() {
                    this.recipeForm = {
                        name: '',
                        description: '',
                        image_url: '',
                        prepTime: 0,
                        cookTime: 0,
                        servings: 1,
                        difficulty: 'medium',
                        cuisine: 'Indian',
                        mealType: 'lunch',
                        dietType: 'veg',
                        cost: 0,
                        ingredients: [],
                        instructions: [],
                        nutritionInfo: {
                            calories: 0,
                            protein: 0,
                            carbs: 0,
                            fat: 0
                        }
                    };
                },
                
                // User Management
                openAddUserModal() {
                    this.editingUser = false;
                    this.editingUserId = null;
                    this.resetUserForm();
                    this.showAddUserModal = true;
                },
                
                async addUser() {
                    if (!this.token || this.userRole !== 'admin') return;
                    
                    this.addUserLoading = true;
                    
                    try {
                        // Simulate API call
                        await new Promise(resolve => setTimeout(resolve, 1000));
                        
                        // Create a new user
                        const user = {
                            id: Math.floor(Math.random() * 1000),
                            username: this.userForm.username,
                            email: this.userForm.email,
                            role: this.userForm.role,
                            is_verified: this.userForm.isVerified,
                            created_at: new Date().toISOString(),
                            mealPlans: 0,
                            shoppingLists: 0,
                            nutritionLogs: 0
                        };
                        
                        this.adminUsers.unshift(user);
                        this.filteredAdminUsers.unshift(user);
                        this.showAddUserModal = false;
                        this.showNotification('success', 'User Added', 'User has been added successfully');
                        
                        // Reset form
                        this.resetUserForm();
                    } catch (error) {
                        console.error('Error adding user:', error);
                        this.showNotification('error', 'Add Failed', 'An error occurred while adding the user');
                    } finally {
                        this.addUserLoading = false;
                    }
                },
                
                async updateUser() {
                    if (!this.token || this.userRole !== 'admin' || !this.editingUserId) return;
                    
                    this.addUserLoading = true;
                    
                    try {
                        // Simulate API call
                        await new Promise(resolve => setTimeout(resolve, 1000));
                        
                        // Find the user in the array
                        const index = this.adminUsers.findIndex(u => u.id === this.editingUserId);
                        const filteredIndex = this.filteredAdminUsers.findIndex(u => u.id === this.editingUserId);
                        
                        if (index !== -1) {
                            // Update user in array
                            this.adminUsers[index] = {
                                ...this.adminUsers[index],
                                username: this.userForm.username,
                                email: this.userForm.email,
                                role: this.userForm.role,
                                is_verified: this.userForm.isVerified
                            };
                            
                            // Update filtered array
                            if (filteredIndex !== -1) {
                                this.filteredAdminUsers[filteredIndex] = { ...this.adminUsers[index] };
                            }
                            
                            // Update password if provided
                            if (this.userForm.password) {
                                // In a real app, this would update the password in the database
                            }
                            
                            this.showAddUserModal = false;
                            this.showNotification('success', 'User Updated', 'User has been updated successfully');
                            
                            // Reset form
                            this.resetUserForm();
                        } else {
                            this.showNotification('error', 'Update Failed', 'User not found');
                        }
                    } catch (error) {
                        console.error('Error updating user:', error);
                        this.showNotification('error', 'Update Failed', 'An error occurred while updating the user');
                    } finally {
                        this.addUserLoading = false;
                    }
                },
                
                async deleteUser(userId) {
                    if (!this.token || this.userRole !== 'admin') return;
                    
                    if (!confirm('Are you sure you want to delete this user?')) return;
                    
                    try {
                        // Simulate API call
                        await new Promise(resolve => setTimeout(resolve, 500));
                        
                        this.adminUsers = this.adminUsers.filter(u => u.id !== userId);
                        this.filteredAdminUsers = this.filteredAdminUsers.filter(u => u.id !== userId);
                        this.showNotification('success', 'User Deleted', 'User has been deleted successfully');
                    } catch (error) {
                        console.error('Error deleting user:', error);
                        this.showNotification('error', 'Delete Failed', 'An error occurred while deleting the user');
                    }
                },
                
                viewUserDetails(user) {
                    this.viewingUser = user;
                    this.showViewUserModal = true;
                },
                
                editUser(user) {
                    this.editingUser = true;
                    this.editingUserId = user.id;
                    
                    // Populate the form with user data
                    this.userForm = {
                        username: user.username,
                        email: user.email,
                        password: '', // Don't pre-fill password
                        role: user.role,
                        isVerified: user.is_verified
                    };
                    
                    this.showAddUserModal = true;
                },
                
                closeUserModal() {
                    this.showAddUserModal = false;
                    this.editingUser = false;
                    this.editingUserId = null;
                    this.resetUserForm();
                },
                
                resetUserForm() {
                    this.userForm = {
                        username: '',
                        email: '',
                        password: '',
                        role: 'user',
                        isVerified: false
                    };
                },
                
                // Discount Management
                openAddDiscountModal() {
                    this.editingDiscount = false;
                    this.editingDiscountId = null;
                    this.resetDiscountForm();
                    this.showAddDiscountModal = true;
                },
                
                async addDiscount() {
                    if (!this.token || this.userRole !== 'admin') return;
                    
                    this.addDiscountLoading = true;
                    
                    try {
                        const payload = {
                            title: this.discountForm.title,
                            description: this.discountForm.description,
                            code: this.discountForm.code,
                            discount_type: 'percentage',
                            discount_value: parseFloat(this.discountForm.percentage) || 0,
                            min_amount: parseFloat(this.discountForm.minAmount) || 0,
                            max_discount: parseFloat(this.discountForm.maxDiscount) || 0,
                            start_date: this.discountForm.startDate || null,
                            expiry_date: this.discountForm.expiryDate || null,
                            applicable_items: this.discountForm.applicableItems || 'all',
                            is_active: Boolean(this.discountForm.isActive),
                            max_usage: parseInt(this.discountForm.maxUsage || 0)
                        };
                        const response = await fetch('/api/admin/discounts', {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${this.token}` },
                            body: JSON.stringify(payload)
                        });
                        const data = await response.json();
                        if (!response.ok) throw new Error(data.message || 'Failed to create coupon');
                        this.discounts.unshift(data.discount);
                        this.showAddDiscountModal = false;
                        this.showNotification('success', 'Coupon Added', 'Coupon has been added successfully');
                        
                        // Reset form
                        this.resetDiscountForm();
                    } catch (error) {
                        console.error('Error adding discount:', error);
                        this.showNotification('error', 'Add Failed', error.message || 'An error occurred while adding the coupon');
                    } finally {
                        this.addDiscountLoading = false;
                    }
                },
                
                async updateDiscount() {
                    if (!this.token || this.userRole !== 'admin' || !this.editingDiscountId) return;
                    
                    this.addDiscountLoading = true;
                    
                    try {
                        const payload = {
                            title: this.discountForm.title,
                            description: this.discountForm.description,
                            discount_type: 'percentage',
                            discount_value: parseFloat(this.discountForm.percentage) || 0,
                            min_amount: parseFloat(this.discountForm.minAmount) || 0,
                            max_discount: parseFloat(this.discountForm.maxDiscount) || 0,
                            start_date: this.discountForm.startDate || null,
                            expiry_date: this.discountForm.expiryDate || null,
                            applicable_items: this.discountForm.applicableItems || 'all',
                            is_active: Boolean(this.discountForm.isActive)
                        };
                        const response = await fetch(`/api/admin/discounts/${this.editingDiscountId}`, {
                            method: 'PUT',
                            headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${this.token}` },
                            body: JSON.stringify(payload)
                        });
                        const data = await response.json();
                        if (!response.ok) throw new Error(data.message || 'Failed to update coupon');
                        const index = this.discounts.findIndex(d => d.id === this.editingDiscountId);
                        if (index !== -1) this.discounts[index] = data.discount;
                        this.showAddDiscountModal = false;
                        this.showNotification('success', 'Coupon Updated', 'Coupon has been updated successfully');
                        this.resetDiscountForm();
                    } catch (error) {
                        console.error('Error updating discount:', error);
                        this.showNotification('error', 'Update Failed', error.message || 'An error occurred while updating the coupon');
                    } finally {
                        this.addDiscountLoading = false;
                    }
                },
                
                async deleteDiscount(discountId) {
                    if (!this.token || this.userRole !== 'admin') return;
                    
                    if (!confirm('Are you sure you want to delete this discount?')) return;
                    
                    try {
                        const response = await fetch(`/api/admin/discounts/${discountId}`, {
                            method: 'DELETE',
                            headers: { 'Authorization': `Bearer ${this.token}` }
                        });
                        const data = await response.json();
                        if (!response.ok) throw new Error(data.message || 'Failed to delete coupon');
                        this.discounts = this.discounts.filter(d => d.id !== discountId);
                        this.showNotification('success', 'Coupon Deleted', 'Coupon has been deleted successfully');
                    } catch (error) {
                        console.error('Error deleting discount:', error);
                        this.showNotification('error', 'Delete Failed', error.message || 'An error occurred while deleting the coupon');
                    }
                },
                
                async sendDiscount(discount) {
                    if (!this.token || this.userRole !== 'admin') return;
                    
                    try {
                        const response = await fetch('/api/admin/notifications', {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json',
                                'Authorization': `Bearer ${this.token}`
                            },
                            body: JSON.stringify({
                                send_to_all: true,
                                type: 'info',
                                title: `Coupon: ${discount.code}`,
                                message: `${discount.title} is now available. Use code ${discount.code} before ${discount.expiry_date || 'expiry'}.`
                            })
                        });
                        const data = await response.json();
                        if (!response.ok) throw new Error(data.message || 'Failed to send coupon');
                        this.showNotification('success', 'Coupon Sent', `Coupon "${discount.title}" has been sent to users`);
                    } catch (error) {
                        console.error('Error sending discount:', error);
                        this.showNotification('error', 'Send Failed', error.message || 'An error occurred while sending the coupon');
                    }
                },
                
                editDiscount(discount) {
                    this.editingDiscount = true;
                    this.editingDiscountId = discount.id;
                    
                    // Populate the form with discount data
                    this.discountForm = {
                        title: discount.title,
                        description: discount.description,
                        code: discount.code,
                        percentage: discount.percentage || discount.discount_value || 0,
                        minAmount: discount.minAmount || discount.min_amount || 0,
                        maxDiscount: discount.maxDiscount || discount.max_discount || 0,
                        maxUsage: discount.max_usage || 0,
                        startDate: discount.start_date,
                        expiryDate: discount.expiry_date,
                        applicableItems: discount.applicableItems || discount.applicable_items || 'all',
                        specificItems: discount.specificItems || '',
                        isActive: discount.isActive !== undefined ? discount.isActive : Boolean(discount.is_active)
                    };
                    
                    this.showAddDiscountModal = true;
                },
                
                closeDiscountModal() {
                    this.showAddDiscountModal = false;
                    this.editingDiscount = false;
                    this.editingDiscountId = null;
                    this.resetDiscountForm();
                },
                
                resetDiscountForm() {
                    this.discountForm = {
                        title: '',
                        description: '',
                        code: '',
                        percentage: 0,
                        minAmount: 0,
                        maxDiscount: 0,
                        maxUsage: 0,
                        startDate: '',
                        expiryDate: '',
                        applicableItems: 'all',
                        specificItems: '',
                        isActive: true
                    };
                },
                
                // Ingredient Management
                openIngredientModal() {
                    if (!this.scannedProduct) return;
                    
                    // Initialize the ingredient form with the current product's ingredients
                    this.ingredientForm.ingredients = this.scannedProduct.ingredients ? [...this.scannedProduct.ingredients] : [];
                    this.showIngredientModal = true;
                },
                
                closeIngredientModal() {
                    this.showIngredientModal = false;
                    this.ingredientForm.ingredients = [];
                },
                
                addNewIngredient() {
                    this.productForm.ingredients.push({
                        id: Math.floor(Math.random() * 1000),
                        name: '',
                        safety_level: ''
                    });
                },
                
                removeIngredient(index) {
                    this.productForm.ingredients.splice(index, 1);
                },
                
                addNewIngredientToProduct() {
                    this.ingredientForm.ingredients.push({
                        id: Math.floor(Math.random() * 1000),
                        name: '',
                        safety_level: ''
                    });
                },
                
                removeIngredientFromProduct(index) {
                    this.ingredientForm.ingredients.splice(index, 1);
                },
                
                saveIngredients() {
                    if (!this.scannedProduct) return;
                    
                    // Update the scanned product with the new ingredients
                    this.scannedProduct.ingredients = [...this.ingredientForm.ingredients];
                    
                    // Also update the product in the database if it exists
                    const productIndex = this.productDatabase.findIndex(p => p.id === this.scannedProduct.id);
                    if (productIndex !== -1) {
                        this.productDatabase[productIndex].ingredients = [...this.ingredientForm.ingredients];
                    }
                    
                    this.closeIngredientModal();
                    this.showNotification('success', 'Ingredients Updated', 'Product ingredients have been updated successfully');
                },
                
                // Recipe Ingredient Management
                addNewRecipeIngredient() {
                    this.recipeForm.ingredients.push({
                        name: '',
                        quantity: ''
                    });
                },
                
                removeRecipeIngredient(index) {
                    this.recipeForm.ingredients.splice(index, 1);
                },
                
                // Recipe Instruction Management
                addNewInstruction() {
                    this.recipeForm.instructions.push('');
                },
                
                removeInstruction(index) {
                    this.recipeForm.instructions.splice(index, 1);
                },
                
                // Product Allergen Management
                addNewAllergen() {
                    this.productForm.allergens.push('');
                },
                
                removeAllergen(index) {
                    this.productForm.allergens.splice(index, 1);
                },
                
                // Product Health Insight Management
                addNewHealthInsight() {
                    this.productForm.health_insights.push('');
                },
                
                removeHealthInsight(index) {
                    this.productForm.health_insights.splice(index, 1);
                },
                
                // Filter functions for admin
                filterAdminProducts() {
                    const searchTerm = this.adminProductsSearch.toLowerCase();
                    if (searchTerm) {
                        this.filteredAdminProducts = this.adminProducts.filter(product => 
                            product.name.toLowerCase().includes(searchTerm) ||
                            product.brand.toLowerCase().includes(searchTerm) ||
                            product.category.toLowerCase().includes(searchTerm)
                        );
                    } else {
                        this.filteredAdminProducts = [...this.adminProducts];
                    }
                },
                
                filterAdminUsers() {
                    const searchTerm = this.adminUsersSearch.toLowerCase();
                    if (searchTerm) {
                        this.filteredAdminUsers = this.adminUsers.filter(user => 
                            user.username.toLowerCase().includes(searchTerm) ||
                            user.email.toLowerCase().includes(searchTerm)
                        );
                    } else {
                        this.filteredAdminUsers = [...this.adminUsers];
                    }
                },
                
                // Contact Form
                submitContactForm() {
                    if (this.contactForm.name && this.contactForm.email && this.contactForm.subject && this.contactForm.message) {
                        this.showNotification('success', 'Message Sent', 'Thank you for contacting us. We will get back to you soon!');
                        
                        // Reset form
                        this.contactForm = {
                            name: '',
                            email: '',
                            subject: '',
                            message: ''
                        };
                    } else {
                        this.showNotification('error', 'Form Incomplete', 'Please fill all required fields');
                    }
                },
                
                // Utility Functions
                formatDate(dateString) {
                    if (!dateString) return '';
                    
                    const date = new Date(dateString);
                    return date.toLocaleDateString('en-US', {
                        year: 'numeric',
                        month: 'short',
                        day: 'numeric'
                    });
                },

                normalizeAlternativesForForm(alternatives) {
                    if (!Array.isArray(alternatives)) return [];
                    return alternatives
                        .map((alt) => {
                            if (typeof alt === 'string') return { name: alt, image_url: '', product_id: null };
                            if (alt && typeof alt === 'object') {
                                return {
                                    name: alt.name || alt.title || '',
                                    image_url: alt.image_url || '',
                                    product_id: alt.product_id || alt.id || null
                                };
                            }
                            return { name: '', image_url: '', product_id: null };
                        })
                        .filter((alt) => alt.name && alt.name.trim().length > 0);
                },

                serializeAlternativesForApi(alternatives) {
                    if (!Array.isArray(alternatives)) return [];
                    return alternatives
                        .map((alt) => ({
                            name: String(alt.name || '').trim(),
                            image_url: String(alt.image_url || '').trim(),
                            product_id: alt.product_id ? Number(alt.product_id) : null
                        }))
                        .filter((alt) => alt.name.length > 0);
                },

                addNewAlternative() {
                    this.productForm.healthier_alternatives.push({ name: '', image_url: '', product_id: null });
                },

                removeAlternative(index) {
                    this.productForm.healthier_alternatives.splice(index, 1);
                },

                async openAlternativeProduct(alt) {
                    if (!alt) return;
                    if (alt.product_id) {
                        const product = this.productDatabase.find((p) => Number(p.id) === Number(alt.product_id));
                        if (product) {
                            this.viewProductDetails(product);
                            return;
                        }
                        if (this.token) {
                            try {
                                const response = await fetch(`/api/product/${Number(alt.product_id)}`, {
                                    headers: { 'Authorization': `Bearer ${this.token}` }
                                });
                                const data = await response.json();
                                if (response.ok && data.product) {
                                    this.viewProductDetails(data.product);
                                    return;
                                }
                            } catch (e) {
                                console.error('Alternative product fetch failed:', e);
                            }
                        }
                    }
                    if (alt.id) {
                        const product = this.productDatabase.find((p) => Number(p.id) === Number(alt.id));
                        if (product) {
                            this.viewProductDetails(product);
                            return;
                        }
                        if (this.token) {
                            try {
                                const response = await fetch(`/api/product/${Number(alt.id)}`, {
                                    headers: { 'Authorization': `Bearer ${this.token}` }
                                });
                                const data = await response.json();
                                if (response.ok && data.product) {
                                    this.viewProductDetails(data.product);
                                    return;
                                }
                            } catch (e) {
                                console.error('Alternative product fetch failed:', e);
                            }
                        }
                    }
                    if (alt.image_url) {
                        window.open(alt.image_url, '_blank');
                    }
                },
                
                showNotification(type, title, message) {
                    this.notification = {
                        show: true,
                        type,
                        title,
                        message
                    };
                    
                    // Auto hide after 5 seconds
                    setTimeout(() => {
                        this.notification.show = false;
                    }, 5000);
                },
                
                // Inventory Management
                async loadInventoryItems() {
                    if (!this.token) return;
                    
                    try {
                        const response = await fetch('/api/inventory', {
                            headers: {
                                'Authorization': `Bearer ${this.token}`
                            }
                        });
                        
                        if (response.ok) {
                            const data = await response.json();
                            this.inventoryItems = data.items || [];
                            this.myInventoryItems = [...this.inventoryItems];
                        } else {
                            // Fallback to demo/local storage for demo mode
                            this.inventoryItems = JSON.parse(localStorage.getItem('demo_inventory_' + (this.user ? this.user.id : '')) || '[]');
                            this.myInventoryItems = [...this.inventoryItems];
                        }
                    } catch (error) {
                        console.error('Error loading inventory:', error);
                        this.inventoryItems = JSON.parse(localStorage.getItem('demo_inventory_' + (this.user ? this.user.id : '')) || '[]');
                        this.myInventoryItems = [...this.inventoryItems];
                    }
                },
                
                async loadInventoryAlerts() {
                    if (!this.token) return;
                    
                    try {
                        const response = await fetch('/api/inventory/alerts', {
                            headers: {
                                'Authorization': `Bearer ${this.token}`
                            }
                        });
                        
                        if (response.ok) {
                            const data = await response.json();
                            this.inventoryAlerts = data.alerts || [];
                            this.unreadAlertCount = this.inventoryAlerts.filter(a => !a.is_read).length;
                        } else {
                            this.inventoryAlerts = [];
                            this.unreadAlertCount = 0;
                        }
                    } catch (error) {
                        console.error('Error loading inventory alerts:', error);
                        this.inventoryAlerts = [];
                        this.unreadAlertCount = 0;
                    }
                },
                
                getInventoryStatus(item) {
                    if (item.expiry_date && new Date(item.expiry_date) <= new Date()) {
                        return 'expired';
                    }
                    if (item.expiry_date && new Date(item.expiry_date) <= new Date(Date.now() + 7 * 24 * 60 * 60 * 1000)) {
                        return 'expiring_soon';
                    }
                    if (item.quantity <= item.min_threshold) {
                        return 'low_stock';
                    }
                    return 'normal';
                },
                
                getInventoryStatusText(item) {
                    const status = this.getInventoryStatus(item);
                    switch (status) {
                        case 'expired': return 'Expired';
                        case 'expiring_soon': return 'Expiring Soon';
                        case 'low_stock': return 'Low Stock';
                        default: return 'Normal';
                    }
                },
                
                getInventoryStatusClass(item) {
                    const status = this.getInventoryStatus(item);
                    switch (status) {
                        case 'expired': return 'bg-red-100 text-red-800';
                        case 'expiring_soon': return 'bg-yellow-100 text-yellow-800';
                        case 'low_stock': return 'bg-orange-100 text-orange-800';
                        default: return 'bg-green-100 text-green-800';
                    }
                },
                
                async loadProductsList() {
                    try {
                        const response = await fetch('/api/products?per_page=100', {
                            headers: { 'Authorization': `Bearer ${this.token}` }
                        });
                        if (response.ok) {
                            const data = await response.json();
                            this.products = data.products || data.items || [];
                        } else {
                            this.products = [...this.productDatabase];
                        }
                    } catch (error) {
                        console.error('Error loading products:', error);
                        this.products = [...this.productDatabase];
                    }
                },
                
                openAddInventoryModal() {
                    if (this.userRole !== 'admin') {
                        this.showNotification('error', 'Access Denied', 'Only administrators can add inventory items from this view.');
                        return;
                    }
                    this.editingInventoryItem = false;
                    this.inventoryForm = {
                        product_id: '',
                        quantity: 0,
                        unit: 'pieces',
                        min_threshold: 1,
                        expiry_date: '',
                        location: '',
                        notes: ''
                    };
                    // Load products for dropdown
                    if (this.products.length === 0) {
                        this.loadProductsList();
                    }
                    this.showInventoryModal = true;
                },
                
                editInventoryItem(item) {
                    if (this.userRole !== 'admin') {
                        this.showNotification('error', 'Access Denied', 'Only administrators can edit inventory items from this view.');
                        return;
                    }
                    this.editingInventoryItem = item;
                    this.inventoryForm = {
                        product_id: item.product_id,
                        quantity: item.quantity,
                        unit: item.unit,
                        min_threshold: item.min_threshold,
                        expiry_date: item.expiry_date || '',
                        location: item.location || '',
                        notes: item.notes || ''
                    };
                    // Load products for dropdown
                    if (this.products.length === 0) {
                        this.loadProductsList();
                    }
                    this.showInventoryModal = true;
                },
                
                closeInventoryModal() {
                    this.showInventoryModal = false;
                    this.editingInventoryItem = false;
                },
                
                async addInventoryItem() {
                    if (!this.token) return;
                    
                    this.inventoryLoading = true;
                    
                    try {
                        const response = await fetch('/api/inventory', {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json',
                                'Authorization': `Bearer ${this.token}`
                            },
                            body: JSON.stringify(this.inventoryForm)
                        });
                        
                        if (response.ok) {
                            const data = await response.json();
                            const newItem = data.item || data;
                            this.inventoryItems.push(newItem);
                            this.closeInventoryModal();
                            this.showNotification('success', 'Item Added', 'Inventory item has been added successfully');
                            await this.loadInventoryAlerts();
                        } else {
                            // Demo mode fallback: save to localStorage
                            const selectedProduct = this.products.find(p => p.id == this.inventoryForm.product_id);
                            const newItem = {
                                id: Date.now(),
                                user_id: this.user ? this.user.id : 1,
                                product_id: parseInt(this.inventoryForm.product_id),
                                product: selectedProduct || null,
                                quantity: parseFloat(this.inventoryForm.quantity),
                                unit: this.inventoryForm.unit,
                                min_threshold: parseFloat(this.inventoryForm.min_threshold),
                                expiry_date: this.inventoryForm.expiry_date || null,
                                location: this.inventoryForm.location || null,
                                notes: this.inventoryForm.notes || null,
                                is_active: true,
                                created_at: new Date().toISOString(),
                                updated_at: new Date().toISOString()
                            };
                            this.inventoryItems.push(newItem);
                            localStorage.setItem('demo_inventory_' + (this.user ? this.user.id : ''), JSON.stringify(this.inventoryItems));
                            this.closeInventoryModal();
                            this.showNotification('success', 'Item Added', 'Inventory item has been added successfully');
                        }
                    } catch (error) {
                        console.error('Error adding inventory item:', error);
                        // Demo mode fallback
                        const selectedProduct = this.products.find(p => p.id == this.inventoryForm.product_id);
                        const newItem = {
                            id: Date.now(),
                            user_id: this.user ? this.user.id : 1,
                            product_id: parseInt(this.inventoryForm.product_id),
                            product: selectedProduct || null,
                            quantity: parseFloat(this.inventoryForm.quantity),
                            unit: this.inventoryForm.unit,
                            min_threshold: parseFloat(this.inventoryForm.min_threshold),
                            expiry_date: this.inventoryForm.expiry_date || null,
                            location: this.inventoryForm.location || null,
                            notes: this.inventoryForm.notes || null,
                            is_active: true,
                            created_at: new Date().toISOString(),
                            updated_at: new Date().toISOString()
                        };
                        this.inventoryItems.push(newItem);
                        localStorage.setItem('demo_inventory_' + (this.user ? this.user.id : ''), JSON.stringify(this.inventoryItems));
                        this.closeInventoryModal();
                        this.showNotification('success', 'Item Added', 'Inventory item added (demo mode)');
                    } finally {
                        this.inventoryLoading = false;
                    }
                },
                
                async updateInventoryItem() {
                    if (!this.token) return;
                    
                    this.inventoryLoading = true;
                    
                    try {
                        const response = await fetch(`/api/inventory/${this.editingInventoryItem.id}`, {
                            method: 'PUT',
                            headers: {
                                'Content-Type': 'application/json',
                                'Authorization': `Bearer ${this.token}`
                            },
                            body: JSON.stringify(this.inventoryForm)
                        });
                        
                        if (response.ok) {
                            const data = await response.json();
                            const updatedItem = data.item || data;
                            const index = this.inventoryItems.findIndex(item => item.id === updatedItem.id);
                            if (index !== -1) {
                                this.inventoryItems[index] = updatedItem;
                            }
                            this.closeInventoryModal();
                            this.showNotification('success', 'Item Updated', 'Inventory item has been updated successfully');
                            await this.loadInventoryAlerts();
                        } else {
                            // Demo mode fallback
                            const index = this.inventoryItems.findIndex(item => item.id === this.editingInventoryItem.id);
                            if (index !== -1) {
                                const selectedProduct = this.products.find(p => p.id == this.inventoryForm.product_id);
                                this.inventoryItems[index] = {
                                    ...this.inventoryItems[index],
                                    product_id: parseInt(this.inventoryForm.product_id),
                                    product: selectedProduct || this.inventoryItems[index].product,
                                    quantity: parseFloat(this.inventoryForm.quantity),
                                    unit: this.inventoryForm.unit,
                                    min_threshold: parseFloat(this.inventoryForm.min_threshold),
                                    expiry_date: this.inventoryForm.expiry_date || null,
                                    location: this.inventoryForm.location || null,
                                    notes: this.inventoryForm.notes || null,
                                    updated_at: new Date().toISOString()
                                };
                                localStorage.setItem('demo_inventory_' + (this.user ? this.user.id : ''), JSON.stringify(this.inventoryItems));
                            }
                            this.closeInventoryModal();
                            this.showNotification('success', 'Item Updated', 'Inventory item updated (demo mode)');
                        }
                    } catch (error) {
                        console.error('Error updating inventory item:', error);
                        const index = this.inventoryItems.findIndex(item => item.id === this.editingInventoryItem.id);
                        if (index !== -1) {
                            const selectedProduct = this.products.find(p => p.id == this.inventoryForm.product_id);
                            this.inventoryItems[index] = {
                                ...this.inventoryItems[index],
                                product_id: parseInt(this.inventoryForm.product_id),
                                product: selectedProduct || this.inventoryItems[index].product,
                                quantity: parseFloat(this.inventoryForm.quantity),
                                unit: this.inventoryForm.unit,
                                min_threshold: parseFloat(this.inventoryForm.min_threshold),
                                expiry_date: this.inventoryForm.expiry_date || null,
                                location: this.inventoryForm.location || null,
                                notes: this.inventoryForm.notes || null,
                                updated_at: new Date().toISOString()
                            };
                            localStorage.setItem('demo_inventory_' + (this.user ? this.user.id : ''), JSON.stringify(this.inventoryItems));
                        }
                        this.closeInventoryModal();
                        this.showNotification('success', 'Item Updated', 'Inventory item updated (demo mode)');
                    } finally {
                        this.inventoryLoading = false;
                    }
                },
                
                async deleteInventoryItem(itemId) {
                    if (this.userRole !== 'admin') {
                        this.showNotification('error', 'Access Denied', 'Only administrators can delete inventory items from this view.');
                        return;
                    }
                    if (!this.token) return;
                    
                    if (!confirm('Are you sure you want to delete this inventory item?')) return;
                    
                    try {
                        const response = await fetch(`/api/inventory/${itemId}`, {
                            method: 'DELETE',
                            headers: {
                                'Authorization': `Bearer ${this.token}`
                            }
                        });
                        
                        if (response.ok) {
                            this.inventoryItems = this.inventoryItems.filter(item => item.id !== itemId);
                            this.showNotification('success', 'Item Deleted', 'Inventory item has been deleted successfully');
                            await this.loadInventoryAlerts();
                        } else {
                            // Demo mode fallback
                            this.inventoryItems = this.inventoryItems.filter(item => item.id !== itemId);
                            localStorage.setItem('demo_inventory_' + (this.user ? this.user.id : ''), JSON.stringify(this.inventoryItems));
                            this.showNotification('success', 'Item Deleted', 'Inventory item has been deleted');
                        }
                    } catch (error) {
                        console.error('Error deleting inventory item:', error);
                        this.inventoryItems = this.inventoryItems.filter(item => item.id !== itemId);
                        localStorage.setItem('demo_inventory_' + (this.user ? this.user.id : ''), JSON.stringify(this.inventoryItems));
                        this.showNotification('success', 'Item Deleted', 'Inventory item has been deleted');
                    }
                },
                
                async markAlertRead(alertId) {
                    if (!this.token) return;
                    
                    try {
                        const response = await fetch(`/api/inventory/alerts/${alertId}/read`, {
                            method: 'PUT',
                            headers: {
                                'Authorization': `Bearer ${this.token}`
                            }
                        });
                        
                        if (response.ok) {
                            this.inventoryAlerts = this.inventoryAlerts.filter(a => a.id !== alertId);
                            this.unreadAlertCount = this.inventoryAlerts.filter(a => !a.is_read).length;
                            this.showNotification('success', 'Alert Read', 'Alert has been marked as read');
                        }
                    } catch (error) {
                        console.error('Error marking alert as read:', error);
                    }
                },
                
                viewInventoryItem(itemId) {
                    const item = this.inventoryItems.find(i => i.id === itemId);
                    if (item) {
                        // Could open a modal to view item details
                        this.showNotification('info', 'View Item', `Viewing details for ${item.product ? item.product.name : 'Unknown Product'}`);
                    }
                }
            }
        }
    
