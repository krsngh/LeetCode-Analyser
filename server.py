import json
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

COMPANY_PREP = {
    "Google": [
        {"num": 1, "title": "Two Sum", "slug": "two-sum", "diff": "Easy"},
        {"num": 146, "title": "LRU Cache", "slug": "lru-cache", "diff": "Medium"},
        {"num": 200, "title": "Number of Islands", "slug": "number-of-islands", "diff": "Medium"},
        {"num": 42, "title": "Trapping Rain Water", "slug": "trapping-rain-water", "diff": "Hard"},
        {"num": 1048, "title": "Longest String Chain", "slug": "longest-string-chain", "diff": "Medium"},
        {"num": 56, "title": "Merge Intervals", "slug": "merge-intervals", "diff": "Medium"},
        {"num": 79, "title": "Word Search", "slug": "word-search", "diff": "Medium"},
        {"num": 23, "title": "Merge k Sorted Lists", "slug": "merge-k-sorted-lists", "diff": "Hard"},
        {"num": 394, "title": "Decode String", "slug": "decode-string", "diff": "Medium"},
        {"num": 15, "title": "3Sum", "slug": "3sum", "diff": "Medium"},
    ],
    "Amazon": [
        {"num": 1, "title": "Two Sum", "slug": "two-sum", "diff": "Easy"},
        {"num": 200, "title": "Number of Islands", "slug": "number-of-islands", "diff": "Medium"},
        {"num": 146, "title": "LRU Cache", "slug": "lru-cache", "diff": "Medium"},
        {"num": 56, "title": "Merge Intervals", "slug": "merge-intervals", "diff": "Medium"},
        {"num": 21, "title": "Merge Two Sorted Lists", "slug": "merge-two-sorted-lists", "diff": "Easy"},
        {"num": 207, "title": "Course Schedule", "slug": "course-schedule", "diff": "Medium"},
        {"num": 973, "title": "K Closest Points to Origin", "slug": "k-closest-points-to-origin", "diff": "Medium"},
        {"num": 127, "title": "Word Ladder", "slug": "word-ladder", "diff": "Hard"},
        {"num": 3, "title": "Longest Substring Without Repeating Characters", "slug": "longest-substring-without-repeating-characters", "diff": "Medium"},
        {"num": 5, "title": "Longest Palindromic Substring", "slug": "longest-palindromic-substring", "diff": "Medium"},
    ],
    "Meta": [
        {"num": 415, "title": "Add Strings", "slug": "add-strings", "diff": "Easy"},
        {"num": 680, "title": "Valid Palindrome II", "slug": "valid-palindrome-ii", "diff": "Easy"},
        {"num": 560, "title": "Subarray Sum Equals K", "slug": "subarray-sum-equals-k", "diff": "Medium"},
        {"num": 71, "title": "Simplify Path", "slug": "simplify-path", "diff": "Medium"},
        {"num": 124, "title": "Binary Tree Maximum Path Sum", "slug": "binary-tree-maximum-path-sum", "diff": "Hard"},
        {"num": 236, "title": "Lowest Common Ancestor of a Binary Tree", "slug": "lowest-common-ancestor-of-a-binary-tree", "diff": "Medium"},
        {"num": 133, "title": "Clone Graph", "slug": "clone-graph", "diff": "Medium"},
        {"num": 199, "title": "Binary Tree Right Side View", "slug": "binary-tree-right-side-view", "diff": "Medium"},
        {"num": 215, "title": "Kth Largest Element in an Array", "slug": "kth-largest-element-in-an-array", "diff": "Medium"},
        {"num": 31, "title": "Next Permutation", "slug": "next-permutation", "diff": "Medium"},
    ],
    "Apple": [
        {"num": 1, "title": "Two Sum", "slug": "two-sum", "diff": "Easy"},
        {"num": 20, "title": "Valid Parentheses", "slug": "valid-parentheses", "diff": "Easy"},
        {"num": 198, "title": "House Robber", "slug": "house-robber", "diff": "Medium"},
        {"num": 146, "title": "LRU Cache", "slug": "lru-cache", "diff": "Medium"},
        {"num": 42, "title": "Trapping Rain Water", "slug": "trapping-rain-water", "diff": "Hard"},
        {"num": 238, "title": "Product of Array Except Self", "slug": "product-of-array-except-self", "diff": "Medium"},
        {"num": 53, "title": "Maximum Subarray", "slug": "maximum-subarray", "diff": "Medium"},
        {"num": 15, "title": "3Sum", "slug": "3sum", "diff": "Medium"},
        {"num": 56, "title": "Merge Intervals", "slug": "merge-intervals", "diff": "Medium"},
        {"num": 11, "title": "Container With Most Water", "slug": "container-with-most-water", "diff": "Medium"},
    ],
    "Microsoft": [
        {"num": 1, "title": "Two Sum", "slug": "two-sum", "diff": "Easy"},
        {"num": 20, "title": "Valid Parentheses", "slug": "valid-parentheses", "diff": "Easy"},
        {"num": 146, "title": "LRU Cache", "slug": "lru-cache", "diff": "Medium"},
        {"num": 200, "title": "Number of Islands", "slug": "number-of-islands", "diff": "Medium"},
        {"num": 54, "title": "Spiral Matrix", "slug": "spiral-matrix", "diff": "Medium"},
        {"num": 48, "title": "Rotate Image", "slug": "rotate-image", "diff": "Medium"},
        {"num": 138, "title": "Copy List with Random Pointer", "slug": "copy-list-with-random-pointer", "diff": "Medium"},
        {"num": 206, "title": "Reverse Linked List", "slug": "reverse-linked-list", "diff": "Easy"},
        {"num": 73, "title": "Set Matrix Zeroes", "slug": "set-matrix-zeroes", "diff": "Medium"},
        {"num": 236, "title": "Lowest Common Ancestor of a Binary Tree", "slug": "lowest-common-ancestor-of-a-binary-tree", "diff": "Medium"},
    ],
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Content-Type": "application/json",
}


def normalize_username(raw_value: str) -> str:
    # Drop any ?query or #fragment from a pasted profile URL first.
    value = raw_value.strip().split("?")[0].split("#")[0]
    return value.rstrip("/").split("/")[-1].lstrip("@")


def fetch_question_details(title_slug):
    query = """
    query questionData($titleSlug: String!) {
      question(titleSlug: $titleSlug) {
        difficulty
        topicTags { name }
      }
    }
    """
    try:
        response = requests.post(
            "https://leetcode.com/graphql",
            json={"query": query, "variables": {"titleSlug": title_slug}},
            headers=HEADERS,
            timeout=5,
        )
        if response.status_code == 200:
            data = response.json().get("data", {}).get("question")
            if data:
                return {
                    "slug": title_slug,
                    "difficulty": data.get("difficulty", "Unknown"),
                    "topics": [tag.get("name") for tag in data.get("topicTags", [])],
                }
    except requests.RequestException:
        pass

    return {"slug": title_slug, "difficulty": "Unknown", "topics": []}


def calculate_readiness_score(easy, medium, hard, streak_bonus_days):
    base_score = (easy * 1) + (medium * 3) + (hard * 5)
    target_benchmark = 1500
    bonus = streak_bonus_days * 2
    return min(100.0, round(((base_score + bonus) / target_benchmark) * 100, 1))


def analyze_integrity(recent_acs, ac_subs, total_subs, contest_data, user_calendar, solved_data, tags_dict):
    score = 100
    flags = []

    hard_ac = next((item["count"] for item in ac_subs if item["difficulty"] == "Hard"), 0)
    hard_total = next((item["count"] for item in total_subs if item["difficulty"] == "Hard"), 0)
    if hard_ac > 30 and hard_total > 0:
        hard_rate = hard_ac / hard_total
        if hard_rate > 0.85:
            score -= 20
            flags.append(
                f"<b>Too Perfect:</b> Hard acceptance rate is {hard_rate * 100:.1f}%. Normal range is 30-60%."
            )

    total_solved = solved_data.get("All", 0)
    if total_solved > 400 or hard_ac > 80:
        if not contest_data or contest_data.get("rating", 1500) < 1400:
            score -= 15
            flags.append(
                f"<b>Contest Mismatch:</b> {total_solved} problems solved but contest rating is missing or extremely low (<1400)."
            )

    if total_solved > 50 and user_calendar:
        max_daily_subs = max(user_calendar.values()) if user_calendar else 0
        if max_daily_subs > (total_solved * 0.4):
            score -= 20
            flags.append("<b>Burst Grind:</b> Over 40% of lifetime problems were submitted in a single day.")

    if recent_acs and len(recent_acs) >= 2:
        accepted_submissions = sorted(recent_acs, key=lambda item: int(item["timestamp"]))
        lang_switches = 0

        for index in range(1, len(accepted_submissions)):
            previous = accepted_submissions[index - 1]
            current = accepted_submissions[index]
            gap = int(current["timestamp"]) - int(previous["timestamp"])
            difficulty = current.get("difficulty", "Unknown")
            title = current.get("title", "Unknown")

            if previous["titleSlug"] != current["titleSlug"]:
                if gap < 60:
                    if difficulty == "Hard":
                        score -= 30
                        flags.append(
                            f"<b>High Alert:</b> Solved '{title}' (Hard) in {gap}s. Highly likely copy-pasted."
                        )
                    elif difficulty == "Medium":
                        score -= 15
                        flags.append(f"<b>Warning:</b> Solved '{title}' (Medium) in {gap}s. Unusually fast.")
                elif gap < 180 and difficulty == "Hard":
                    score -= 10
                    flags.append(
                        f"<b>Warning:</b> Solved '{title}' (Hard) in {gap // 60}m {gap % 60}s. Extremely fast."
                    )

            if previous.get("lang") and current.get("lang") and previous["lang"] != current["lang"] and gap < 300:
                lang_switches += 1

        if lang_switches >= 3:
            score -= 15
            flags.append(
                f"<b>Language Hopper:</b> Switched languages {lang_switches} times consecutively within short timespans."
            )

    advanced_count = sum(item["problemsSolved"] for item in tags_dict.get("advanced", [])) if tags_dict.get("advanced") else 0
    fundamental_count = (
        sum(item["problemsSolved"] for item in tags_dict.get("fundamental", [])) if tags_dict.get("fundamental") else 0
    )
    if advanced_count > 0 and fundamental_count > 0 and advanced_count > fundamental_count * 2:
        score -= 10
        flags.append(
            f"<b>Missing Foundation:</b> Has {advanced_count} advanced-tag problems solved, but only {fundamental_count} fundamental-tag problems."
        )

    if score >= 90:
        status_msg = "Organic Activity: Profile cadence and skill markers appear natural."
    elif score >= 60:
        status_msg = "Questionable: Profile shows anomalies requiring technical probing."
    else:
        status_msg = "Highly Suspicious: Extreme probability of automated or copy-pasted solutions."

    return max(0, score), flags, status_msg


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/analyze")
def analyze():
    raw_username = request.args.get("username", "")
    username = normalize_username(raw_username)
    if not username:
        return jsonify({"error": "No username provided"}), 400

    stats_query = """query getUserProfile($username: String!) {
      matchedUser(username: $username) {
        submitStats {
          acSubmissionNum { difficulty count }
          totalSubmissionNum { difficulty count }
        }
        tagProblemCounts {
          advanced { tagName problemsSolved }
          intermediate { tagName problemsSolved }
          fundamental { tagName problemsSolved }
        }
      }
      userContestRanking(username: $username) {
        rating
        globalRanking
      }
      recentAcSubmissionList(username: $username, limit: 20) {
        id title titleSlug timestamp lang
      }
    }"""
    calendar_query = """query userProfileCalendar($username: String!) {
      matchedUser(username: $username) {
        userCalendar { submissionCalendar }
      }
    }"""

    try:
        profile_response = requests.post(
            "https://leetcode.com/graphql",
            json={"query": stats_query, "variables": {"username": username}},
            headers=HEADERS,
            timeout=10,
        )
        profile_response.raise_for_status()
        profile_data = profile_response.json().get("data", {})

        user_info = profile_data.get("matchedUser")
        if not user_info:
            return jsonify({"error": "User not found on LeetCode."}), 404

        recent_acs = profile_data.get("recentAcSubmissionList", [])
        unique_slugs = list({submission["titleSlug"] for submission in recent_acs})
        question_dict = {}

        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = {executor.submit(fetch_question_details, slug): slug for slug in unique_slugs}
            for future in as_completed(futures):
                result = future.result()
                question_dict[result["slug"]] = result

        enriched_acs = []
        for submission in recent_acs:
            details = question_dict.get(submission["titleSlug"], {})
            submission["difficulty"] = details.get("difficulty", "Unknown")
            submission["topics"] = details.get("topics", [])
            enriched_acs.append(submission)

        ac_subs = user_info.get("submitStats", {}).get("acSubmissionNum", [])
        solved_data = {"All": 0, "Easy": 0, "Medium": 0, "Hard": 0}
        for item in ac_subs:
            solved_data[item.get("difficulty")] = item.get("count", 0)

        tags_dict = user_info.get("tagProblemCounts", {})
        unique_tags = []
        for level in ["intermediate", "advanced"]:
            if tags_dict.get(level):
                unique_tags.extend(tags_dict[level])

        strengths = [item["tagName"] for item in sorted(unique_tags, key=lambda tag: tag.get("problemsSolved", 0), reverse=True)[:3]]

        all_tags = []
        for level in ["fundamental", "intermediate", "advanced"]:
            if tags_dict.get(level):
                all_tags.extend(tags_dict[level])

        tracked_topics = {
            topic: 0
            for topic in [
                "Dynamic Programming",
                "Tree",
                "Graph",
                "Binary Search",
                "Two Pointers",
                "Sorting",
                "Greedy",
                "Backtracking",
            ]
        }
        for item in all_tags:
            name = item.get("tagName")
            if name in tracked_topics:
                tracked_topics[name] = item.get("problemsSolved", 0)

        weaknesses = []
        for topic, _ in sorted(tracked_topics.items(), key=lambda pair: pair[1]):
            if topic not in strengths:
                weaknesses.append(topic)
                if len(weaknesses) == 3:
                    break

        total_counts = {
            "Array": 0,
            "String": 0,
            "Hash Table": 0,
            "Dynamic Programming": 0,
            "Math": 0,
            "Sorting": 0,
            "Greedy": 0,
            "Graph": 0,
            "Tree": 0,
            "Database": 0,
        }
        for item in all_tags:
            name = item.get("tagName")
            if name in total_counts:
                total_counts[name] = item.get("problemsSolved", 0)

        calendar_response = requests.post(
            "https://leetcode.com/graphql",
            json={"query": calendar_query, "variables": {"username": username}},
            headers=HEADERS,
            timeout=10,
        )
        calendar_response.raise_for_status()
        calendar_str = (
            calendar_response.json()
            .get("data", {})
            .get("matchedUser", {})
            .get("userCalendar", {})
            .get("submissionCalendar", "{}")
        )
        active_days = len(json.loads(calendar_str)) if calendar_str else 0

        readiness_score = calculate_readiness_score(
            solved_data["Easy"],
            solved_data["Medium"],
            solved_data["Hard"],
            active_days,
        )

        total_subs = user_info.get("submitStats", {}).get("totalSubmissionNum", [])
        contest_data = profile_data.get("userContestRanking")
        user_calendar = json.loads(calendar_str) if calendar_str else {}

        integrity_score, flags, status_msg = analyze_integrity(
            enriched_acs,
            ac_subs,
            total_subs,
            contest_data,
            user_calendar,
            solved_data,
            tags_dict,
        )

        prep_guide = {}
        for company, questions in COMPANY_PREP.items():
            prep_guide[company] = []
            for question in questions:
                if question["slug"] not in unique_slugs:
                    prep_guide[company].append(question)
                if len(prep_guide[company]) == 5:
                    break

        return jsonify(
            {
                "success": True,
                "solved": solved_data,
                "readinessScore": readiness_score,
                "strengths": strengths,
                "weaknesses": weaknesses,
                "integrity": {
                    "score": integrity_score,
                    "flags": flags,
                    "statusMsg": status_msg,
                },
                "recentAcs": enriched_acs,
                "companyPrep": prep_guide,
                "topicCounts": total_counts,
            }
        )
    except requests.RequestException as exc:
        return jsonify({"error": f"LeetCode request failed: {exc}"}), 502
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
