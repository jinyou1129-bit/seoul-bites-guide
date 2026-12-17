#!/usr/bin/env python3
"""Publish one original guide per run; stop cleanly when the queue is exhausted."""
from datetime import datetime, timezone, timedelta
from html import escape as esc
from pathlib import Path
import re
import shutil
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent.parent
BASE='https://jinyou1129-bit.github.io/seoul-bites-guide/'
# slug, title, introduction, foods (name: advice), outing plan, question and answer
TOPICS=[
('hongdae-late-night-food-guide','Hongdae Late-Night Food Guide: What to Eat After Dark','Hongdae is a lively university neighborhood where a late dinner can be as casual as a snack between music venues.', [('Korean fried chicken (치킨)','Share a crispy or sweet-spicy portion; ask if half-and-half flavors are available.'),('Tteokbokki (떡볶이)','Chewy rice cakes in spicy sauce make a warming snack. Ask about the heat level.'),('Gimbap (김밥)','Seaweed rice rolls are portable; fillings range from vegetables and egg to tuna or meat.'),('Korean barbecue (고기구이)','For a longer meal, check the per-person minimum and total price before sitting down.')], 'Start with a small snack, then share a sit-down main. Plan the trip back: the subway does not run all night, and schedules vary.', 'Can I find food late at night in Hongdae?', 'Many restaurants serve dinner late, but individual kitchens close at different times. Check current hours before setting out.'),
('mangwon-market-food-guide','Mangwon Market Food Guide: A First-Timer’s Walk','Mangwon Market (망원시장) is a neighborhood market where visitors can build a meal from several small purchases.', [('Dakgangjeong (닭강정)','Crunchy chicken in a sweet or spicy glaze travels well; ask for a small portion.'),('Hotteok (호떡)','A griddled filled pancake is comforting. Let the very hot filling cool before biting.'),('Gimbap (김밥)','Choose rice rolls with the filling you like; ask about meat, egg or fish if avoiding them.'),('Mandu (만두)','Steamed or fried dumplings are easy to share. Ask about pork or seafood fillings.')], 'Browse before buying, then choose two or three snacks to share. Keep the aisles clear and take your packaging with you.', 'How long should I allow?', 'About one to two hours is a useful starting point for browsing and snacks; allow more for a sit-down meal.'),
('myeongdong-street-food-guide','Myeongdong Street Food Survival Guide','Myeongdong’s shopping streets offer a convenient introduction to snack-style eating; stalls and hours change.', [('Egg bread (계란빵)','Warm, lightly sweet bread with an egg makes an easy snack.'),('Hotteok (호떡)','Let the hot syrup cool before eating and check for nuts.'),('Tornado potato','A spiral-cut potato on a skewer is easy to share; seasoning may include dairy.'),('Grilled skewers (꼬치)','Check the ingredients, price and sauce before ordering.')], 'Walk the street once, compare prices, then share a couple of snacks. Dispose of skewers safely.', 'Are all stalls open every day?', 'No single schedule covers every vendor. Check current trading hours.'),
('korean-fried-chicken-and-beer-guide','Chimaek Guide: Korean Fried Chicken and Beer','Chimaek combines chicken (치킨) and beer (맥주), usually over a relaxed shared meal.', [('Original crispy chicken','Ask whether it is bone-in or boneless and how large the portion is.'),('Yangnyeom chicken (양념치킨)','Sweet-savory red sauce coats the chicken; heat levels vary.'),('Soy garlic chicken','A savory-sweet choice; the glaze may contain soy and wheat.'),('Pickled radish (치킨무)','Cool, crunchy radish is a common accompaniment; check if it costs extra.')], 'Share a chicken and order drinks to suit your group. Nonalcoholic drinks work too; never drink and drive.', 'Do I have to drink beer?', 'No. Soft drinks, water and nonalcoholic options are fine alternatives.'),
('seoul-convenience-store-meal-guide','Seoul Convenience Store Meal Guide','Convenience stores are useful for a quick meal between sightseeing stops. Selection varies by branch.', [('Samgak gimbap (삼각김밥)','Check the filling and follow the numbered wrapper tabs.'),('Cup ramyeon (컵라면)','Follow package directions and check the broth and spice level.'),('Dosirak (도시락)','A boxed meal may include rice, sides and a main; read reheating instructions.'),('Banana milk (바나나우유)','Check for milk and enjoy by the printed use-by date.')], 'Check labels and dates, use seating only where provided, and sort waste as instructed.', 'Are convenience-store meals vegetarian?', 'Not necessarily; broths, sauces and fillings can contain meat or seafood. Check ingredients.'),
('seoul-korean-barbecue-guide','Korean Barbecue in Seoul: A Beginner’s Guide','Korean barbecue is a social meal built around grilling meat and sharing side dishes. Menus and minimum orders differ.', [('Samgyeopsal (삼겹살)','Cook pork belly fully and use clean utensils for cooked meat.'),('Galbi (갈비)','Ribs may be marinated; ask which meat is offered and about allergens.'),('Ssam (쌈)','Wrap grilled meat with greens and a little sauce.'),('Banchan (반찬)','Side dishes vary and can contain seafood; ask about ingredients.')], 'Check the per-person minimum, order a manageable first round, and ask staff for help with the grill.', 'Will staff cook the meat?', 'Service varies. Some restaurants help at the table; others expect diners to grill their own.'),
('seoul-korean-noodle-guide','Korean Noodles in Seoul: What to Order','From warming broth to chilled noodles, Korean noodle dishes suit different seasons and appetites.', [('Kalguksu (칼국수)','Hand-cut wheat noodles often come in broth that may contain anchovy, shellfish or meat.'),('Naengmyeon (냉면)','Cold chewy noodles come in chilled broth or spicy sauce; ask about buckwheat.'),('Jjajangmyeon (짜장면)','Wheat noodles with dark bean sauce often contain pork.'),('Japchae (잡채)','Glass noodles are tossed with vegetables and sometimes meat; ask about soy and sesame.')], 'Choose hot or cold noodles to match the weather and check the broth or sauce.', 'Are noodle broths always vegetarian?', 'No. Anchovy, shellfish and meat broths are common, so check each dish.'),
('seoul-breakfast-food-guide','Breakfast in Seoul: What to Eat Before Sightseeing','Breakfast can be a bakery stop, a rice-and-soup meal or something quick from a convenience store.', [('Gimbap (김밥)','Rice rolls make a portable breakfast; check the filling.'),('Juk (죽)','Rice porridge varieties can contain vegetables, seafood or meat.'),('Bakery bread','A neighborhood bakery is convenient for coffee and a pastry; fillings vary.'),('Gukbap (국밥)','Rice with soup is hearty; ask about broth ingredients and portion size.')], 'Plan around your first attraction and verify morning opening times before traveling.', 'Do all restaurants serve breakfast?', 'No. Some open only for lunch or dinner, so confirm current hours.'),
('insadong-traditional-tea-houses', 'Insadong Traditional Tea Houses & Heritage Sweets', 'Explore traditional tea and sweets in Insadong.', [('Jujube tea (대추차)', 'A warming tea often served sweet.'), ('Omija tea (오미자차)', 'A berry infusion served hot or cold.'), ('Yakgwa (약과)', 'A wheat-based sweet; ask about honey and allergens.'), ('Rice cakes (떡)', 'Fillings vary; ask about nuts.')], 'Check tea-house hours, compare menus and share a pot with sweets.', 'Does all Korean tea contain caffeine?', 'No. Some fruit and herbal infusions do not; check the ingredients.'),
('myeongdong-kbbq-pork-belly-hanwoo', 'Myeongdong K-BBQ Guide: How to Order Pork Belly & Hanwoo Beef', 'Learn how to order barbecue in Myeongdong.', [('Samgyeopsal (삼겹살)', 'Cook pork belly fully.'), ('Hanwoo beef (한우)', 'Confirm cut, portion weight and price.'), ('Ssam (쌈)', 'Wrap cooked meat in greens with condiments.'), ('Banchan (반찬)', 'Ask about seafood and allergens.')], 'Check minimum orders and total cost, then ask staff for help with the grill.', 'Is Hanwoo always the same price?', 'No. Price depends on the cut, grade, portion and restaurant.'),
('seoul-vegetarian-vegan-without-fish-sauce', 'Seoul Vegetarian & Vegan Food Guide: Where to Eat Without Fish Sauce', 'Plan meals by asking about broths, sauces and preparation.', [('Bibimbap (비빔밥)', 'Ask about meat, egg and sauces.'), ('Tofu dishes', 'Ask if broth contains seafood or meat.'), ('Temple food (사찰음식)', 'Confirm ingredients and suitability.'), ('Vegetable gimbap (야채김밥)', 'Check for egg, fish cake and sauces.')], 'Check menus and contact restaurants in advance; explain dietary restrictions.', 'Is kimchi always vegan?', 'No. Kimchi can contain fish sauce or fermented seafood.'),
('seoul-chimaek-chicken-beer-combos', 'Chimaek Culture: Best Korean Fried Chicken & Beer Combos in Seoul', 'Chimaek is the tradition of sharing fried chicken and drinks.', [('Original chicken', 'Ask about bone-in or boneless portions.'), ('Yangnyeom chicken', 'Sweet-spicy sauce varies by restaurant.'), ('Soy garlic chicken', 'Check for soy and wheat.'), ('Drinks', 'Beer and nonalcoholic drinks are options; never drink and drive.')], 'Check prices and ask whether half-and-half flavors are available.', 'Must I order beer?', 'No. Water and nonalcoholic drinks are alternatives.'),
('mangwon-vs-gwangjang-market', 'Mangwon Market vs Gwangjang Market: Which Should You Visit?', 'Compare two markets when planning a food outing.', [('Mangwon Market', 'Browse neighborhood stalls and compare snacks.'), ('Gwangjang Market', 'Check food prices and seating before ordering.'), ('Mandu (만두)', 'Ask about meat or seafood fillings.'), ('Hotteok (호떡)', 'Let the filling cool and check for nuts.')], 'Choose based on location and hours; keep aisles clear and take packaging with you.', 'Can I visit both in one day?', 'It may be possible; allow for travel time and check current hours.'),
('seongsu-cafe-hopping-pastries', 'Seoul Cafe Hopping: Best Pastries and Aesthetic Coffee Shops in Seongsu', 'Seongsu has cafes and creative spaces with changing menus.', [('Coffee', 'Ask about milk alternatives.'), ('Salt bread (소금빵)', 'Ask about dairy and wheat.'), ('Croissants', 'Fillings may contain nuts or dairy.'), ('Seasonal desserts', 'Check ingredients and availability.')], 'Choose nearby cafes, verify current hours and allow walking time.', 'Do all cafes offer plant milk?', 'No. Availability differs by shop.'),
('korean-spice-level-survival', 'Spicy Food Survival Guide: Level 1 to Level 5 Korean Spice Explained', 'Spice scales vary by restaurant and are not universal.', [('Level 1: mild', 'Ask for no added chili when possible.'), ('Levels 2–3: moderate', 'Start small and confirm the restaurant’s own scale.'), ('Level 4: hot', 'Ask how the dish is seasoned.'), ('Level 5: very hot', 'Do not assume another restaurant uses the same scale.')], 'Discuss your tolerance with staff and start mild.', 'Are spice levels standardized?', 'No. Restaurants use different recipes and labels.'),
('seoul-food-allergy-ordering-guide', 'Seoul Food Allergy Guide: Questions to Ask Before Ordering', 'Ingredients and cross-contact vary by restaurant.', [('Broths', 'Ask about shellfish, fish and meat.'), ('Sauces', 'Check for soy, wheat, sesame, nuts and seafood.'), ('Fried foods', 'Ask about shared oil and surfaces.'), ('Desserts', 'Check for milk, eggs, wheat and nuts.')], 'Carry an allergy translation and avoid food if ingredients cannot be confirmed.', 'Can a dish be guaranteed allergen-free?', 'Ask the restaurant about ingredients and handling; cross-contact may still occur.'),
('seoul-solo-dining-guide', 'Solo Dining in Seoul: How to Find a Comfortable Meal', 'Solo travelers can look for individual portions and clear menus.', [('Gukbap (국밥)', 'Check the broth and portion.'), ('Kalguksu (칼국수)', 'Ask about broth ingredients.'), ('Gimbap (김밥)', 'Choose a suitable filling.'), ('Barbecue', 'Check the minimum order before sitting down.')], 'Check menus and hours and ask about minimum orders.', 'Can one person order Korean barbecue?', 'Policies differ; some restaurants have minimum orders.'),
('seoul-market-cash-card-guide', 'Seoul Food Markets: Cash, Cards & Ordering Tips', 'Prepare for different payment policies at markets and stalls.', [('Market snacks', 'Check prices and portions before ordering.'), ('Cash', 'Carry small notes as a backup.'), ('Cards', 'Ask each vendor whether cards are accepted.'), ('Takeaway', 'Ask about packaging or seating charges.')], 'Browse first, confirm payment and follow local waste-sorting instructions.', 'Do all stalls accept cards?', 'No. Payment policies vary by vendor.'),
('seoul-itaewon-hannam-global-food-guide', 'Itaewon & Hannam Global Food Guide: Where to Eat Beyond Korean', 'Itaewon and Hannam-dong hold one of Seoul’s densest clusters of non-Korean restaurants, from taquerias and curry houses to trattorias and kebab shops.', [('Mexican tacos and burritos', 'Portions and spice levels vary; ask whether beans and rice come on the side and check for dairy.'), ('Indian curry and naan', 'Confirm the heat level and ask whether the kitchen uses ghee or cream if you avoid dairy.'), ('Turkish and Middle Eastern plates', 'Kebabs are often grilled to order; ask about yogurt sauces, flatbread and nut garnishes.'), ('Italian pasta and pizza', 'Check whether pork appears in sauces or toppings, and look for a service charge on the bill.')], 'Walk one street before choosing a table; many kitchens close between lunch and dinner. Book ahead on weekend evenings, when groups fill the popular rooms.', 'Do I need a reservation in Itaewon?', 'No for casual spots, but popular restaurants and weekend dinners often need one. Call or check the shop’s booking page the day before.'),
('seoul-ikseon-dong-hanok-cafe-guide', 'Ikseon-dong Hanok Cafe Guide: Coffee and Desserts in the Old Alleys', 'Ikseon-dong’s narrow lanes are lined with hanok houses turned into cafes and dessert shops, a short walk from Insadong and Jongno.', [('Hand-drip coffee', 'Ask about the bean and whether milk alternatives are available; small roasteries rotate single origins.'), ('Croissants and pastries', 'Fillings often include butter, cream or nuts, so ask before ordering if you avoid dairy.'), ('Korean sweets (약과·인절미)', 'Traditional sweets are dense and sweet; share one portion and check for nuts or honey.'), ('Fruit ades and teas', 'Many cafes serve citrus or herbal infusions without caffeine; confirm the base before ordering.')], 'Arrive before midday to walk the alleys while they are quiet, then take a courtyard table and stay a while. Weekends bring queues at the best-known shops.', 'Is Ikseon-dong good on a rainy day?', 'Yes. Most stops are indoors and the lanes are short, but they are narrow and crowded, so bring an umbrella and watch the time.'),
('seoul-sinchon-kondae-student-food-guide', 'Sinchon, Ewha & Konkuk Student Food Guide: Cheap Meals Near Campus', 'The streets around Sinchon, Ewha and Konkuk universities serve cheap, fast meals aimed at students, which makes them useful for budget eating.', [('Set meals (백반·정식)', 'A lunch set usually pairs rice, soup and several sides; ask what is included and whether refills are free.'), ('Fried chicken shops', 'Late-night shops discount whole chickens near campus; check the size and whether delivery is available.'), ('Bunsik stalls', 'Tteokbokki, twigim and gimbap are sold by portion; pay per item and ask about the spice level.'), ('Cafes with study tables', 'Many expect one drink per person for a long stay; read the house rules before settling in.')], 'Eat lunch between 11:30 and 13:00 when sets are cheapest, then walk the side streets behind the main road for smaller shops. Carry small notes for stalls.', 'Is 5,000 won enough for a meal here?', 'Often, at a set-meal shop, gimbap counter or bunsik stall. Sit-down restaurants and chicken shops cost more, especially at dinner.'),
('seoul-gangnam-food-neighborhood-guide', 'Gangnam Food Guide: Barbecue, Sushi and Office Lunch Around Sinnonhyeon', 'Gangnam and Sinnonhyeon mix office lunch counters, barbecue rooms and sushi bars, with prices that run higher than in the older neighborhoods.', [('Korean barbecue', 'Many rooms set a per-person minimum; confirm the total for the table before ordering.'), ('Weekday lunch sets', 'The same restaurant is usually cheaper at lunch; arrive before noon or after one to avoid the queue.'), ('Sushi and raw fish', 'Ask the price of the day’s fish and whether a set includes soup and sides.'), ('Dessert cafes', 'Chains and small bakeries sit side by side; portions can be generous, so check before ordering two.')], 'Use Sinnonhyeon or Gangnam station as your base, eat a weekday lunch set, and save dinner for a barbecue or sushi room you have booked ahead.', 'Is Gangnam expensive for food?', 'It can be. Lunch sets and chains stay reasonable, while barbecue and sushi climb quickly; check the menu posted outside before going in.'),
('seoul-kimchi-jjigae-guide', 'Kimchi Jjigae Guide: How to Order Seoul’s Everyday Kimchi Stew', 'Kimchi jjigae is a bubbling stew of aged kimchi, pork or tuna and tofu, and it is one of the most common everyday meals in Seoul.', [('Pork kimchi jjigae (돼지김치찌개)', 'The standard version; ask about the pork cut and how spicy the broth is.'), ('Tuna kimchi jjigae (참치김치찌개)', 'Canned tuna replaces pork; check whether the kitchen also builds the broth on anchovy or meat stock.'), ('Noodles added (사리)', 'Ramyeon or somyeon noodles go in at the end; ask the price and whether one portion is enough for two.'), ('Side dishes (반찬)', 'Egg roll, seaweed and beansprouts usually arrive free; refills are often included, but ask.')], 'Order one stew for two people with extra rice and let it simmer before the first spoon. Ask for 덜 맵게 if you are sensitive to heat.', 'Is kimchi jjigae always made with pork?', 'No. Tuna, beef and seafood versions exist, and some kitchens make it without meat; ask what the broth is built on.'),
('seoul-doenjang-jjigae-guide', 'Doenjang Jjigae Guide: Korea’s Soybean Paste Stew and What Comes With It', 'Doenjang jjigae is a soybean-paste stew with tofu, zucchini and potato, a milder everyday dish that often arrives as part of a set meal.', [('Doenjang jjigae (된장찌개)', 'The basic stew; ask how salty the paste is and whether the broth uses anchovy or beef stock.'), ('Clam or beef version', 'Seafood and beef additions are common; check for shellfish if you avoid it.'), ('Cheonggukjang (청국장)', 'A stronger fermented soybean stew; taste a small spoon first, because the aroma is intense.'), ('Grilled fish set (생선구이 정식)', 'Often served with doenjang jjigae; ask which fish is available that day.')], 'Order it inside a lunch set, when rice, stew and several sides arrive together at a lower price than the dinner menu.', 'Is doenjang jjigae vegetarian?', 'Rarely by default. Many versions use anchovy or meat stock and can include clams, so ask before ordering.'),
('seoul-yukgaejang-guide', 'Yukgaejang Guide: Seoul’s Spicy Beef and Scallion Soup', 'Yukgaejang is a spicy beef and scallion soup with bean sprouts and fern, a filling bowl that offices order on cold or tiring days.', [('Beef yukgaejang (소고기육개장)', 'The classic; the broth is chili-forward, so ask for less spice if you are unsure.'), ('Chicken yukgaejang (닭육개장)', 'A lighter alternative with shredded chicken; confirm whether the broth still uses beef stock.'), ('Noodles added (사리)', 'Some shops add somyeon or ramyeon to the soup; ask the price and whether it is one portion.'), ('Rice and sides', 'Rice comes separately or is included; check whether refills and extra broth cost extra.')], 'Order one bowl with rice and add noodles only if the shop offers them. It is a quick solo meal, so tables turn fast at lunch.', 'How spicy is yukgaejang?', 'Usually medium to hot, and recipes differ. Ask for 덜 맵게, then taste the broth before adding more chili.'),
('seoul-galbitang-guide', 'Galbitang Guide: Clear Beef Rib Soup in Seoul', 'Galbitang is a clear beef-rib soup simmered for hours and served with rice and a few sides, a gentle and filling meal rather than a spicy one.', [('Galbitang (갈비탕)', 'Clear broth with a beef rib; ask how many ribs come in one portion.'), ('Spicy galbitang (매운갈비탕)', 'A chili version for people who want heat; confirm the level before ordering.'), ('Large-rib version (왕갈비탕)', 'Bigger ribs and a richer broth; one bowl can be enough for a light appetite.'), ('Kkakdugi (깍두기)', 'Diced radish kimchi is the usual partner; refills are normally free, but ask.')], 'Go at lunch when the set price is lower, and season the meat with the salt and pepper on the table. Well-known shops queue on weekends.', 'Is galbitang the same as galbijjim?', 'No. Galbitang is a soup served with rice; galbijjim is braised rib in a sweet soy sauce with almost no liquid.'),
('seoul-dakbal-guide', 'Dakbal Guide: Seoul’s Spicy Chicken Feet for Brave Eaters', 'Dakbal are chicken feet braised in a fiery sauce, a late-night snack that rewards anyone comfortable with heat and chewy texture.', [('Sauce dakbal (양념닭발)', 'The standard red version; ask the spice level and whether the bones are removed.'), ('Grilled dakbal (숯불닭발)', 'Smokier and slightly drier; often served with rice balls to mix into the sauce.'), ('Bone-in or boneless (뼈·순살)', 'Boneless is easier to eat; bone-in has more texture and takes longer.'), ('Rice balls (주먹밥)', 'Order one to cool your mouth; check whether it contains tuna, mayonnaise or sesame.')], 'Start with a mild order and a rice ball, then add a second round if you want more heat. Portions are made for sharing, so go with company.', 'Are chicken feet very spicy?', 'Usually yes. Recipes vary and many shops offer levels, so ask for the mildest and keep a drink and rice nearby.'),
('seoul-tuna-sashimi-guide', 'Tuna Sashimi Guide: How to Order at a Seoul Chamchi Restaurant', 'Tuna restaurants serve set courses of sliced tuna by grade with rice, soup and sides, and the price climbs steeply with the better cuts.', [('Tuna set course (참치 세트)', 'Sets start at a few grades and rise to premium cuts; ask exactly what each grade includes.'), ('Mixed tuna plate (모둠 참치)', 'Order a mixed plate to compare textures; ask how many pieces come per person.'), ('Tuna kimbap and rice bowls', 'Cheaper options at the same restaurants, useful for a light meal.'), ('Soup and sides', 'Often included in a set; confirm whether refills cost extra.')], 'Decide your budget before you sit down, because the top grades multiply the bill, and ask staff to explain the order of the cuts before you start.', 'Is the tuna fresh or frozen?', 'Most tuna is frozen at sea, which is normal for sashimi quality. Ask the staff which cuts arrived fresh that day.'),
('seoul-autumn-seasonal-foods-guide', 'Seoul Autumn Food Guide: Gizzard Shad, Blue Crab and Chestnuts', 'Autumn brings gizzard shad, blue crab, chestnuts and persimmons to Seoul tables, and markets sell them for only a few weeks each year.', [('Gizzard shad (전어)', 'Grilled whole with salt; the season peaks in early autumn and prices fall as supply grows.'), ('Blue crab (꽃게)', 'Steamed or in a spicy stew; ask where the crab comes from and how it is priced.'), ('Chestnuts and sweet potatoes', 'Roasted at market stalls; buy a small bag and check they are hot and split open.'), ('Songpyeon (송편)', 'Half-moon rice cakes sold around Chuseok; ask about fillings, nuts and how long they keep.')], 'Visit a market in the morning for the best selection, and eat seasonal fish in a restaurant unless you have a kitchen to cook it in.', 'When is the best month for autumn food in Seoul?', 'Late September to November covers most of the season, but each ingredient peaks in a different week, so check the market before you plan.'),
('seoul-hangover-food-guide', 'Hangover Food in Seoul: Soups to Order the Morning After', 'Seoul’s hangover cure is a hot bowl served early: bean-sprout rice soup, dried-pollack soup, blood-sausage soup or spicy beef soup.', [('Bean sprout soup (콩나물국밥)', 'A light peppery broth with rice; the usual choice for a delicate stomach.'), ('Dried pollack soup (북엇국)', 'Clear and mild, often with egg; ask whether the fish comes shredded or in strips.'), ('Haejangguk (해장국)', 'Shops sell cabbage, bean-sprout or blood-sausage versions; check what the broth is built on.'), ('Sundae gukbap (순대국밥)', 'Hearty and rich; ask about pork and blood sausage if you avoid either.')], 'Go before 10:00 when hangover shops are full of locals, order the smallest bowl, and drink water with the meal rather than more coffee.', 'Are hangover restaurants open all night?', 'Some are, especially around nightlife districts, but most open early in the morning and close in the afternoon. Check hours before travelling.'),
('seoul-budget-eats-under-10000-won-guide', 'Eating in Seoul for Under 10,000 Won: Where the Cheap Meals Are', 'You can eat well in Seoul for under 10,000 won a meal at market stalls, university streets, gimbap shops and convenience stores.', [('Gimbap and tteokbokki', 'One roll plus a shared portion of rice cakes stays inside the budget; prices are posted per item.'), ('Kalguksu and sujebi', 'Hand-cut noodles and soup dumplings are cheap, filling lunches at market stalls.'), ('Bunsik plates', 'Fried snacks and fish-cake soup are sold by the piece, so build a plate to your budget.'), ('Convenience-store meals', 'A lunch box, drink and side stay under the limit; look for discount stickers near closing time.')], 'Eat your main meal at lunch, when sets and market stalls are cheapest, and fill up on free side dishes and water rather than on drinks.', 'Is 10,000 won enough for dinner?', 'It can be at markets, gimbap counters and noodle shops. Barbecue, sushi and most sit-down dinners cost more.'),
('seoul-family-kid-friendly-dining-guide', 'Eating Out in Seoul With Kids: Family-Friendly Restaurants and Tips', 'Families with young children can find private rooms, early dinner hours and mild menus at family barbecue shops, department stores and large cafes.', [('Private-room barbecue', 'Many shops have rooms for groups; ask about a minimum spend and whether a stroller fits.'), ('Rice and soup sets (백반)', 'Ask for a non-spicy stew and plain rice; most kitchens will leave the chili out.'), ('Department-store food halls', 'Seating, high chairs and toilets make them easy with children; arrive before noon.'), ('Bakery cafes', 'Ask about high chairs and whether outside food is allowed for a toddler.')], 'Book a private room or arrive before 17:30, bring a small snack for the wait, and check the entrance has a lift or step-free access.', 'Do Seoul restaurants have high chairs?', 'Larger restaurants, department stores and cafes often do, while small local shops may not. Call ahead if a high chair matters.'),
('seoul-restaurant-break-time-hours-guide', 'Seoul Restaurant Hours: Break Time, Last Order and Closed Days', 'Many Seoul restaurants close between lunch and dinner and stop taking orders early, so timing a meal matters as much as choosing the place.', [('Break time (브레이크타임)', 'Kitchens often rest from mid-afternoon until dinner; check the door sign or call before travelling.'), ('Last order (라스트오더)', 'Open restaurants still stop taking orders before closing, so ask when you sit down late.'), ('Regular closing day (정기휴무)', 'Many shops close one weekday, often Sunday or Monday; confirm on the door or a map listing.'), ('Holiday closures (명절)', 'Seollal and Chuseok close many independent restaurants for days; chains and department stores usually stay open.')], 'Plan lunch before 14:00 and dinner after 17:30, check the shop’s hours in a map app the same day, and keep a bakery or convenience store as a backup.', 'Why is a restaurant empty at 3 p.m.?', 'It is probably resting between lunch and dinner service. Most reopen in the late afternoon or early evening.')]

# Per-slug card metadata: (filter category, card/sharing image, badge text)
U='https://images.unsplash.com/{}?auto=format&fit=crop&w=1200&q=80'
CARD_META={'hongdae-late-night-food-guide':('street',U.format('photo-1517154421773-0529f29ea451'),'Street Food'),'mangwon-market-food-guide':('market',U.format('photo-1553163147-622ab57be1c7'),'Markets'),'myeongdong-street-food-guide':('street',U.format('photo-1538485399081-7191377e8241'),'Street Food'),'insadong-traditional-tea-houses':('tradition',U.format('photo-1576092768241-dec231879fc3'),'Tradition'),'myeongdong-kbbq-pork-belly-hanwoo':('kbbq',U.format('photo-1546833999-b9f581a1996d'),'K-BBQ'),'mangwon-vs-gwangjang-market':('market',U.format('photo-1541696432-82c6da8ce7bf'),'Markets'),'seongsu-cafe-hopping-pastries':('cafe',U.format('photo-1554118811-1e0d58224f24'),'Cafe'),'seoul-chimaek-chicken-beer-combos':('street',U.format('photo-1612927601601-6638404737ce'),'Street Food'),'seoul-korean-barbecue-guide':('kbbq',U.format('photo-1546833999-b9f581a1996d'),'K-BBQ'),'seoul-vegetarian-vegan-without-fish-sauce':('tradition',U.format('photo-1590301157890-4810ed352733'),'Tradition'),'seoul-itaewon-hannam-global-food-guide':('street',U.format('photo-1612927601601-6638404737ce'),'Street Food'),'seoul-ikseon-dong-hanok-cafe-guide':('cafe',U.format('photo-1554118811-1e0d58224f24'),'Cafe'),'seoul-sinchon-kondae-student-food-guide':('street',U.format('photo-1517154421773-0529f29ea451'),'Street Food'),'seoul-gangnam-food-neighborhood-guide':('kbbq',U.format('photo-1546833999-b9f581a1996d'),'K-BBQ'),'seoul-kimchi-jjigae-guide':('tradition',U.format('photo-1590301157890-4810ed352733'),'Tradition'),'seoul-doenjang-jjigae-guide':('tradition',U.format('photo-1590301157890-4810ed352733'),'Tradition'),'seoul-yukgaejang-guide':('tradition',U.format('photo-1590301157890-4810ed352733'),'Tradition'),'seoul-galbitang-guide':('tradition',U.format('photo-1590301157890-4810ed352733'),'Tradition'),'seoul-dakbal-guide':('street',U.format('photo-1612927601601-6638404737ce'),'Street Food'),'seoul-tuna-sashimi-guide':('market',U.format('photo-1553163147-622ab57be1c7'),'Markets'),'seoul-autumn-seasonal-foods-guide':('market',U.format('photo-1541696432-82c6da8ce7bf'),'Markets'),'seoul-hangover-food-guide':('tradition',U.format('photo-1590301157890-4810ed352733'),'Tradition'),'seoul-budget-eats-under-10000-won-guide':('street',U.format('photo-1538485399081-7191377e8241'),'Street Food'),'seoul-family-kid-friendly-dining-guide':('cafe',U.format('photo-1509440159596-0249088772ff'),'Cafe'),'seoul-restaurant-break-time-hours-guide':('street',U.format('photo-1538485399081-7191377e8241'),'Street Food')}
DEFAULT_CARD=('street',U.format('photo-1538485399081-7191377e8241'),'Street Food')

def render(t,date):
 slug,title,intro,foods,plan,q,a=t
 category,card_img,badge=CARD_META.get(slug,DEFAULT_CARD)
 # Description: the intro alone is often under 50 characters, which search engines
 # rewrite. Extend it with the guide's own first item so the snippet stays useful.
 desc=intro.strip()
 if len(desc)<90:
  desc=(desc.rstrip('.')+'. What to order, how to pay and what to check before you go: '+foods[0][0]+'.') if desc else 'What to order, how to pay and what to check before you go: '+foods[0][0]+'.'
 if len(desc)>158:
  desc=desc[:155].rsplit(' ',1)[0]+'…'
 og_img=card_img.replace('&','&amp;')
 og_block=(f'<meta property="og:type" content="article"><meta property="og:site_name" content="Seoul Bites Guide"><meta property="og:locale" content="en_US">'
  f'<meta property="og:title" content="{esc(title,quote=True)} - Seoul Bites Guide"><meta property="og:description" content="{esc(desc,quote=True)}">'
  f'<meta property="og:url" content="{BASE}{slug}.html"><meta property="og:image" content="{og_img}">'
  f'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
  f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title,quote=True)} - Seoul Bites Guide">'
  f'<meta name="twitter:description" content="{esc(desc,quote=True)}"><meta name="twitter:image" content="{og_img}">')
 items=''.join('<li><strong>'+esc(n)+':</strong> '+esc(d)+'</li>' for n,d in foods)
 faq=''.join('<div class="faq-item"><div class="faq-q">'+esc(x)+'</div><div class="faq-a">'+esc(y)+'</div></div>' for x,y in [(q,a),('How should I handle allergies?','Tell staff about your allergy and ask about ingredients and cross-contact. Never rely on appearance alone.'),('How much should I budget?','Prices vary by shop and portion. Check the displayed menu and confirm the total before ordering.'),('Can I pay by card?','Many businesses accept cards, but policies vary. Carry some cash as a backup.')])
 ad='<div class="ad-slot"><div class="ad-label">Advertisement</div><p>Ad space available &mdash; <a href="./advertise.html">advertise with us</a></p></div>'
 return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(title)} - Seoul Bites Guide</title><meta name="description" content="{esc(desc,quote=True)}"><link rel="canonical" href="{BASE}{slug}.html">{og_block}<link rel="stylesheet" href="./style.css"></head><body><div class="top-bar">Brands: reach travelers planning Korea trips &mdash; <a href="./advertise.html">Advertise here</a></div><header><div class="logo"><a href="./index.html" style="color:var(--primary);text-decoration:none">Seoul Bites Guide</a></div><nav><a href="./index.html#guides">Guides</a><a href="./about.html">About</a><a href="./advertise.html">Advertise</a><a href="./contact.html">Contact</a></nav></header><main class="container"><div class="disclosure">Disclosure: This page may contain affiliate links. If you book through them, we may earn a commission at no extra cost. Some links are affiliate links; they cost you nothing extra.</div><h1 style="font-size:2.1rem;margin-bottom:15px;line-height:1.25">{esc(title)}</h1><p style="color:var(--text-muted);margin-bottom:25px">Published {date}</p><p>{esc(intro)}</p><h2 style="font-size:1.4rem;margin:28px 0 12px;color:var(--primary)">What to try</h2><ul style="margin:12px 0 18px 20px">{items}</ul>{ad}<h2 style="font-size:1.4rem;margin:28px 0 12px;color:var(--primary)">A simple plan</h2><p>{esc(plan)}</p><div class="checklist"><h4>Before you order</h4><ul><li>Confirm prices, portions and payment methods before ordering.</li><li>Ask about allergens and cross-contact; recipes vary by vendor.</li><li>Check current hours and transport schedules; availability changes.</li></ul></div><h2>Book a Seoul food experience</h2><p>Booking links are affiliate links; prices and availability are set by each provider.</p><div><a class="btn" href="https://www.viator.com/Seoul/d973-ttd" rel="sponsored nofollow noopener" target="_blank">Browse Seoul food tours on Viator</a><a class="btn" href="https://www.getyourguide.com/seoul-l197/food-drinks-tc103/" rel="sponsored nofollow noopener" target="_blank">Seoul food tours on GetYourGuide</a><a class="btn" href="https://www.airalo.com/south-korea-esim" rel="sponsored nofollow noopener" target="_blank">Airalo eSIM for Korea</a></div><div class="faq-box"><h3>Frequently Asked Questions</h3>{faq}</div>{ad}<div class="subscribe-box"><h3>Get Free Seoul Food Secrets</h3><p>Fresh food guides and practical tips for exploring Seoul.</p><form class="subscribe-form" action="https://formsubmit.co/6e050f7a56168f151155544eb83bea9a" method="POST"><input type="hidden" name="_subject" value="Newsletter signup from Seoul Bites Guide"><input type="hidden" name="_captcha" value="false"><input type="hidden" name="_next" value="{BASE}{slug}.html?subscribed=1"><input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off"><input type="email" name="email" aria-label="Email address" placeholder="Your email address" required><button type="submit" class="btn">Subscribe</button></form><p class="form-note" id="sub-status" role="status" hidden style="display:none"><strong>Thanks! Your signup was sent.</strong> Look for Seoul food guides in your inbox.</p></div></main><footer><div><a href="./privacy.html">Privacy Policy</a> &bull; <a href="./about.html">About</a> &bull; <a href="./advertise.html">Advertise</a> &bull; <a href="./contact.html">Contact</a></div><div class="disclaimer">Prices and availability change. This is general travel information.</div><div>&copy; {date[:4]} Seoul Bites Guide.</div></footer><script src="./engage.js" defer></script><script>if(location.search.indexOf("subscribed=1")>-1){{var n=document.getElementById("sub-status");if(n){{n.hidden=false;n.style.display="block";}}}}</script></body></html>"""

GRID_RE=re.compile(r'<div[^>]*class="[^"]*\bcard-grid\b[^"]*"[^>]*>',re.I)
GUIDES_RE=re.compile(r'<section[^>]*\bid="guides"[^>]*>',re.I)


def document_ok(html):
 """Is this index.html a complete page, not the external publisher's truncated fragment?"""
 if not (html.lstrip()[:15].lower().startswith('<!doctype')
   and len(GRID_RE.findall(html))==1 and '</html>' in html
   and '<footer' in html and '<header' in html): return False
 # a duplicated guide card (the external publisher adds the same card twice) also
 # fails check_site, so treat it as something repair_index should rebuild away
 links=re.findall(r'class="card-link" href="(?:\./)?([^"]+\.html)"', html)
 return len(links)==len(set(links))


def flatten_nested():
 """Turn `slug.html/slug.html` folders (made by the external publisher) back into pages."""
 for path in [p for p in ROOT.rglob('*.html') if p.is_dir() and '.git' not in p.parts]:
  file_at_name=path.parent/path.name
  inner=next((p for p in sorted(path.rglob(path.name)) if p.is_file()), None)
  if inner.is_file():
   text=inner.read_text(encoding='utf-8',errors='ignore')
   temp=path.parent/(path.name+'.tmpdir')
   path.rename(temp)
   file_at_name.write_text(text,encoding='utf-8')
   shutil.rmtree(temp)
   print('Flattened nested page folder:',path)
  elif not any(p.is_file() for p in path.rglob('*')):
   shutil.rmtree(path)
   print('Removed empty page folder:',path)


def close_unclosed_pages():
 """Close a guide page the external publisher left without </body></html>.

 A page cut off before its closing tags fails check_site ('no closing </html>') and
 stopped the daily publish. Only pages that start like a real document are touched.
 """
 for path in sorted(ROOT.glob('*.html')):
  if not path.is_file() or path.name=='index.html': continue
  html=path.read_text(encoding='utf-8',errors='ignore')
  if '</html>' in html or not html.lstrip()[:15].lower().startswith('<!doctype'): continue
  if '<title>' not in html: continue
  path.write_text(html.rstrip()+'\n</body></html>\n',encoding='utf-8')
  print('Closed unclosed page:',path.name)


def load_sitemap():
 """Parse sitemap.xml, rebuilding it from the real pages when it is corrupt.

 The external publisher edits sitemap.xml URL by URL and sometimes leaves mismatched
 tags (2026-12-17 03:57 UTC run: ParseError mismatched tag). A broken sitemap must not
 stop the daily guide, so rebuild it and parse again.
 """
 ns='http://www.sitemaps.org/schemas/sitemap/0.9'; ET.register_namespace('',ns); site=ROOT/'sitemap.xml'
 if site.exists():
  try:
   tree=ET.parse(site); root=tree.getroot()
   if root.tag=='{'+ns+'}urlset': return tree, root
   print('sitemap.xml has an unexpected root; rebuilding it')
  except ET.ParseError as exc:
   print('sitemap.xml does not parse; rebuilding it:',exc)
 try:
  import rebuild_sitemap
  rebuild_sitemap.main()
  tree=ET.parse(site); root=tree.getroot()
  if root.tag=='{'+ns+'}urlset': return tree, root
 except Exception as exc:
  print('sitemap rebuild failed:',exc)
 root=ET.Element('{'+ns+'}urlset'); tree=ET.ElementTree(root)
 for f in (p for p in sorted(ROOT.glob('*.html')) if p.is_file()):
  u=ET.SubElement(root,'{'+ns+'}url'); ET.SubElement(u,'{'+ns+'}loc').text=BASE+f.name
 return tree, root


def heal_homepage(path):
 """Rebuild a truncated index.html instead of failing the daily publish.

 An external publisher with the account's GitHub token rewrites the homepage from its
 own copy now and then, leaving a fragment with no guides grid, so grid_offset() used to
 stop every scheduled run for days. The stored base document plus every existing card
 is enough to put the page back together.
 """
 html=path.read_text(encoding='utf-8')
 if document_ok(html): return html
 import repair_index
 fixed=repair_index.rebuild()
 if not document_ok(fixed): raise ValueError('could not rebuild index.html into a complete page')
 path.write_text(fixed,encoding='utf-8')
 print('Healed index.html: rebuilt the page from scripts/index_base.html,',len(fixed),'bytes')
 return fixed


def grid_offset(index):
 """Position in index.html where the next guide card goes (right after the grid's opening tag).

 The grid is found by class, not by an exact string, so a changed attribute order or
 extra class names do not break the daily publish. Errors say what is missing instead
 of failing later in the pipeline.
 """
 grids=GRID_RE.findall(index)
 if len(grids)==1:
  if not GUIDES_RE.search(index): print('Warning: guides section id missing in index.html')
  return GRID_RE.search(index).end()
 if len(grids)>1: raise ValueError(f'{len(grids)} card grids in index.html; expected exactly one')
 section=GUIDES_RE.search(index)
 if section:
  first=index.find('<article class="card"',section.end())
  if first!=-1: return first
  close=index.find('</section>',section.end())
  if close!=-1: return close
 raise ValueError('No guides grid in index.html: expected <div class="card-grid"> inside <section id="guides">')


def verify_document(html,name):
 """A publish must never leave index.html as a bare fragment again.

 The homepage is the only page every guide links back to; when its <!doctype>/<head>/
 <footer> skeleton disappears the site renders as raw markup and the sitemap stops
 being refreshed. Check the shape before anything is written.
 """
 if not html.lstrip()[:15].lower().startswith('<!doctype'):
  raise ValueError('index.html does not start with <!doctype; refusing to publish')
 if len(GRID_RE.findall(html))!=1: raise ValueError('index.html must keep exactly one card grid')
 for needle in ('</head>','<header','<footer','</html>'):
  if needle not in html: raise ValueError('index.html lost its '+needle+' block; refusing to publish')
 if html.count('href="./'+name+'"')+html.count('href="'+name+'"')!=2:
  raise ValueError('expected the new card link twice (title + read more), found another count')


def main():
 flatten_nested()
 close_unclosed_pages()
 pending=[t for t in TOPICS if not (ROOT/(t[0]+'.html')).exists()]
 nested=[t[0] for t in pending if (ROOT/(t[0]+'.html')).is_dir()]
 if nested:
  # A directory with the page name turns /slug.html into a 404; stop instead of publishing into it.
  raise ValueError('nested page folders must be flattened first: '+', '.join(nested))
 topic=pending[0] if pending else None
 if topic is None:
  print('Editorial queue exhausted; add new topics before the next post.'); return
 name=topic[0]+'.html'
 if '/' in name or '\\' in name or not name.endswith('.html'):
  raise ValueError('invalid page name: '+name)
 date=datetime.now(timezone(timedelta(hours=9))).date().isoformat(); path=ROOT/'index.html'; index=heal_homepage(path); href='./'+name
 if not index.lstrip()[:15].lower().startswith('<!doctype'):
  raise ValueError('index.html does not start with <!doctype; refusing to publish')
 offset=grid_offset(index)
 body_end=index.find('</body>')
 if body_end!=-1 and offset>body_end: raise ValueError('Guides grid sits outside </body> in index.html; refusing to publish')
 if re.search(r'href="(?:\./)?'+re.escape(name)+r'"',index):
  raise ValueError('Guide already linked; refusing duplicate')
 category,card_img,badge=CARD_META.get(topic[0],DEFAULT_CARD)
 short=topic[2] if len(topic[2])<=125 else topic[2][:122].rsplit(' ',1)[0]+'…'
 card=('<article class="card" data-category="'+category+'"><div class="card-img-wrapper"><img class="card-img" src="'+card_img.replace('&','&amp;')+'" alt="'+esc(topic[1],quote=True)+'" loading="lazy"><div class="card-overlay"><span class="badge-tag badge-'+category+'">'+badge+'</span><span class="badge reading-time">6 min read</span></div></div><h3><a class="card-link" href="'+href+'">'+esc(topic[1])+'</a></h3><p>'+esc(short)+'</p><a href="'+href+'">Read guide &rarr;</a></article>')
 ns='http://www.sitemaps.org/schemas/sitemap/0.9'; ET.register_namespace('',ns); site=ROOT/'sitemap.xml'
 tree,root=load_sitemap()
 locs={x.text for x in root.findall('{'+ns+'}url/{'+ns+'}loc')}
 if BASE+name not in locs:
  u=ET.SubElement(root,'{'+ns+'}url'); ET.SubElement(u,'{'+ns+'}loc').text=BASE+name; ET.SubElement(u,'{'+ns+'}lastmod').text=date
 page=ROOT/name
 if page.is_dir(): raise ValueError('refusing to write '+name+': a directory with that name exists')
 page.write_text(render(topic,date),encoding='utf-8')
 new_index=index[:offset]+card+index[offset:]
 verify_document(new_index,name)
 path.write_text(new_index,encoding='utf-8'); ET.indent(tree,space='  '); tree.write(site,encoding='utf-8',xml_declaration=True)
 try:
  import repair_index
  print('articles.html:',repair_index.write_archive(),'guides')
 except Exception as e:
  print('archive not refreshed:',e)
 print('Published',name,'on',date)
 try:
  import add_engage, add_seo_meta, add_structured_data, improve_seo, add_related_links, rebuild_sitemap
  import fix_placeholders, build_v3, rebuild_rss, submit_indexnow
  add_seo_meta.main()
  improve_seo.main()
  add_related_links.main()
  add_structured_data.main()
  add_engage.main()
  build_v3.main()
  fix_placeholders.main()
  rebuild_sitemap.main()
  rebuild_rss.main()
  submit_indexnow.main()
 except Exception as e:
  print('SEO blocks not refreshed:',e)
 try:
  import check_site
  if check_site.main()!=0: raise SystemExit('site check failed; fix the problems before the next publish')
 except ImportError:
  pass
 publish_from_ci()


def publish_from_ci():
 """Commit and push here when the run is in GitHub Actions, with a rebase retry.

 The hourly external publisher moves main during the run, and the workflow's own
 `git push` then fails with 'fetch first' and the whole daily run is red. Pushing from
 here (the step that follows then finds a clean index and says nothing) makes the run
 survive that race. Outside Actions this does nothing, so local runs never push.
 """
 import os, subprocess, time
 if os.environ.get('GITHUB_ACTIONS')!='true': return
 ident=['-c','user.name=github-actions[bot]',
  '-c','user.email=41898282+github-actions[bot]@users.noreply.github.com']
 def git(*args): return subprocess.run(['git',*ident,*args],cwd=ROOT,capture_output=True,text=True)
 git('add','-A')
 if git('diff','--cached','--quiet').returncode==0:
  print('Nothing to publish from this run.'); return
 git('commit','-m','Publish daily Seoul food guide')
 last=''
 for attempt in range(3):
  push=git('push','origin','HEAD:main')
  if push.returncode==0:
   print('Pushed the daily guide on attempt',attempt+1); return
  last=push.stderr
  time.sleep(5+attempt*5)
  git('fetch','origin','main')
  rebase=git('rebase','origin/main')
  if rebase.returncode!=0:
   git('rebase','--abort'); last=rebase.stderr; break
 raise SystemExit('could not push the daily guide: '+last.strip()[:400])


if __name__=='__main__': main()
