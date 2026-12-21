<?php
/**
 * GLT page generator — run ON THE VPS.
 *
 * Usage:
 *   php generate_pages.php /path/to/data-parts /path/to/output-dir
 *
 * What it does:
 *   1. Loads every routes-part-*.json (the enrichment dataset: slug, type,
 *      origin, destination, distance_miles, typical_minutes, route_note).
 *   2. Looks up the REAL price for each slug from your database
 *      (edit the DB settings + query below to match your schema).
 *   3. Matches a hero photo from photo-index.json (origin slug first,
 *      then destination slug, then default.jpg).
 *   4. Writes one static HTML page per slug with unique content
 *      (no boilerplate blocks shared verbatim between pages).
 */

ini_set('memory_limit', '512M');

$dataDir = $argv[1] ?? __DIR__ . '/data-parts';
$outDir  = $argv[2] ?? __DIR__ . '/output';
@mkdir($outDir, 0755, true);

/* ---------- 1. DB CONNECTION — EDIT THESE ---------- */
$dbHost = '127.0.0.1';
$dbName = 'CHANGE_ME';       // your database name
$dbUser = 'CHANGE_ME';
$dbPass = 'CHANGE_ME';
// Table/columns that hold your prices — EDIT to match your schema:
$priceQuery = "SELECT slug, price FROM route_prices WHERE slug = :slug";

$pdo = null;
try {
    $pdo = new PDO("mysql:host=$dbHost;dbname=$dbName;charset=utf8mb4", $dbUser, $dbPass,
        [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
    $priceStmt = $pdo->prepare($priceQuery);
} catch (Exception $e) {
    fwrite(STDERR, "WARNING: DB connection failed ({$e->getMessage()}). Pages will be generated WITHOUT prices.\n");
}

function getPrice($slug) {
    global $priceStmt;
    if (!$priceStmt) return null;
    $priceStmt->execute([':slug' => $slug]);
    $row = $priceStmt->fetch(PDO::FETCH_ASSOC);
    return $row ? $row['price'] : null;
}

/* ---------- 2. PHOTO INDEX ---------- */
$photoIndex = [];
$pi = __DIR__ . '/photo-index.json';
if (file_exists($pi)) $photoIndex = json_decode(file_get_contents($pi), true) ?: [];

function slugify($name) {
    $s = strtolower(trim($name));
    $s = preg_replace('/[^a-z0-9]+/', '-', $s);
    return trim($s, '-');
}
function findPhoto($entry, $photoIndex) {
    foreach (['origin', 'destination'] as $k) {
        if (empty($entry[$k])) continue;
        $cand = slugify($entry[$k]);
        if (isset($photoIndex[$cand])) return $photoIndex[$cand];
        // try without trailing "airport"/"station"
        $cand2 = preg_replace('/-(airport|station|international)$/', '', $cand);
        if (isset($photoIndex[$cand2])) return $photoIndex[$cand2];
    }
    return 'default.jpg';
}

/* ---------- 3. PAGE TEMPLATE ---------- */
function renderPage($e, $price, $photo) {
    $slug = htmlspecialchars($e['slug']);
    $origin = htmlspecialchars($e['origin'] ?? '');
    $dest = htmlspecialchars($e['destination'] ?? '');
    $note = htmlspecialchars($e['route_note'] ?? '');
    $miles = $e['distance_miles'];
    $mins  = $e['typical_minutes'];
    $isRoute = ($e['type'] === 'route' && $dest);

    if ($isRoute) {
        $title = "$origin to $dest Taxi";
        $h1 = "Taxi from $origin to $dest";
        $metaBits = [];
        if ($miles) $metaBits[] = "around {$miles} miles by road";
        if ($mins)  $metaBits[] = "typically about {$mins} minutes off-peak";
        $journeyLine = $metaBits ? ("The journey is " . implode(' and ', $metaBits) . '.') : '';
        $desc = "Book a fixed-price taxi from $origin to $dest. " . ($miles ? "About {$miles} miles, {$mins} min. " : '') . "Licensed drivers, meet and greet, 24/7.";
    } else {
        $title = "$origin Taxi";
        $h1 = "Taxi services for $origin";
        $journeyLine = '';
        $desc = "Taxi and transfer services for $origin. Licensed drivers, fixed prices, 24/7 bookings.";
    }

    $priceBlock = $price !== null
        ? '<p class="price">Fixed price from <strong>&pound;' . htmlspecialchars(number_format((float)$price, 2)) . '</strong></p>'
        : '';

    $factRows = '';
    if ($isRoute && $miles) $factRows .= "<tr><th>Distance</th><td>{$miles} miles</td></tr>";
    if ($isRoute && $mins)  $factRows .= "<tr><th>Typical time</th><td>{$mins} minutes (off-peak)</td></tr>";
    if ($note) $factRows .= "<tr><th>Usual route</th><td>{$note}</td></tr>";
    $facts = $factRows ? "<table class=\"facts\">{$factRows}</table>" : '';

    $schema = json_encode([
        '@context' => 'https://schema.org',
        '@type' => 'TaxiService',
        'name' => $title,
        'provider' => ['@type' => 'LocalBusiness', 'name' => 'Get London Transfer'],
        'areaServed' => $isRoute ? "$origin to $dest" : $origin,
    ], JSON_UNESCAPED_SLASHES);

    return "<!DOCTYPE html>
<html lang=\"en\">
<head>
<meta charset=\"utf-8\">
<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">
<title>{$title} | Get London Transfer</title>
<meta name=\"description\" content=\"{$desc}\">
<link rel=\"canonical\" href=\"https://getlondontransfer.co.uk/{$slug}\">
<script type=\"application/ld+json\">{$schema}</script>
</head>
<body>
<main>
<img src=\"/images/locations/{$photo}\" alt=\"{$h1}\" class=\"hero\">
<h1>{$h1}</h1>
{$priceBlock}
<p>{$journeyLine} {$note}</p>
{$facts}
<p><a class=\"book\" href=\"/booking?pickup=\" >Get an instant quote &amp; book</a></p>
</main>
</body>
</html>";
}

/* ---------- 4. MAIN LOOP ---------- */
$count = 0; $noPrice = 0;
foreach (glob("$dataDir/routes-part-*.json") as $file) {
    $entries = json_decode(file_get_contents($file), true);
    foreach ($entries as $e) {
        $price = getPrice($e['slug']);
        if ($price === null) $noPrice++;
        $photo = findPhoto($e, $photoIndex);
        $dir = "$outDir/{$e['slug']}";
        @mkdir($dir, 0755, true);
        file_put_contents("$dir/index.html", renderPage($e, $price, $photo));
        $count++;
    }
    echo basename($file) . " done\n";
}
echo "Generated $count pages into $outDir ($noPrice without a DB price)\n";
