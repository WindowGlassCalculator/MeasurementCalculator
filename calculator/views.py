
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.db.models import Q
from .models import CalculationHistory


def decimal_to_dori(value):
    value = float(value)
    inch = int(value)
    dori = round((value - inch) * 8, 1)

    if dori >= 8:
        inch += 1
        dori -= 8

    if dori % 1 == 0.5:
        return f"{inch}.{int(dori)}½"

    return f"{inch}.{int(dori)}"


def dori_to_units(value):
    value = str(value).strip()
    half = "½" in value
    value = value.replace("½", "")

    if "." in value:
        inch, dori = value.split(".", 1)
        inch = int(inch)
        dori = int(dori)
    else:
        inch = int(value)
        dori = 0

    units = inch * 16
    units += dori * 2

    if half:
        units += 1

    return units


def units_to_dori(units):
    units = int(units)
    inch = units // 16
    remaining = units % 16
    dori = remaining // 2
    half = remaining % 2

    if half:
        return f"{inch}.{dori}½"

    return f"{inch}.{dori}"


def bearing_patti(value):
    value = str(value).strip()

    if "." in value:
        inch_part, dori_part = value.split(".", 1)
    else:
        inch_part = value
        dori_part = "0"

    inch = int(inch_part)
    dori = int(dori_part)

    if dori < 0 or dori > 8:
        raise ValueError("Dori must be between 0 and 8")

    inch = inch - 6
    total_dori = (inch * 8) + dori
    result_dori = total_dori / 2
    result_inch = int(result_dori // 8)
    remaining_dori = result_dori % 8

    if remaining_dori == int(remaining_dori):
        return f"{result_inch}.{int(remaining_dori)}"

    whole_dori = int(remaining_dori)
    return f"{result_inch}.{whole_dori}½"


def handle_interlock(value):
    value = str(value).strip()

    if "." in value:
        inch_part, dori_part = value.split(".", 1)
        inch = int(inch_part)
        dori = int(dori_part)
    else:
        inch = int(value)
        dori = 0

    inch = inch - 1
    dori = dori - 4

    if dori < 0:
        inch = inch - 1
        dori = dori + 8

    return f"{inch}.{dori}"


def glass_bearing(value):
    bearing = bearing_patti(value)
    half = "½" in bearing
    bearing = bearing.replace("½", "")

    if "." in bearing:
        inch_part, dori_part = bearing.split(".", 1)
        inch = int(inch_part)
        dori = int(dori_part)
    else:
        inch = int(bearing)
        dori = 0

    units = inch * 16
    units += dori * 2

    if half:
        units += 1

    units += 8
    return units_to_dori(units)


def glass_handle(value):
    handle = handle_interlock(value)

    if "." in handle:
        inch_part, dori_part = handle.split(".", 1)
        inch = int(inch_part)
        dori = int(dori_part)
    else:
        inch = int(handle)
        dori = 0

    inch = inch - 3
    return f"{inch}.{dori}"


def get_ui(request):
    if request.session.get("language") == "mr":
        return {
            "language": "mr",
            "app_name": "विंडो ग्लास कॅल्क्युलेटर",
            "subtitle": "विंडो मोजमाप कॅल्क्युलेटर",
            "measurement": "विंडोचे मोजमाप",
            "width": "रुंदी",
            "height": "उंची",
            "enter_width": "रुंदी टाका",
            "enter_height": "उंची टाका",
            "calculate": "गणना करा",
            "result": "गणनेचा निकाल",
            "bearing": "बेअरिंग पट्टी",
            "handle": "हँडल इंटरलॉक",
            "glass": "ग्लास",
            "glass_bearing": "ग्लास बेअरिंग पट्टी",
            "glass_handle": "ग्लास हँडल इंटरलॉक",
            "new_calculation": "नवीन गणना",
            "history": "गणनेचा इतिहास",
            "menu": "मेनू",
            "change_language": "भाषा बदला",
            "date": "दिनांक",
            "time": "वेळ",
            "no_history": "अजून कोणताही इतिहास उपलब्ध नाही.",
            "search_placeholder": "मोजमाप किंवा तारीख शोधा...",
            "search_button": "शोधा",
            "back": "कॅल्क्युलेटरवर परत जा",
            "error": "कृपया योग्य मोजमाप टाका.",
            "top": "वरची बाजू",
            "bottom": "खालची बाजू",
            "left": "डावी बाजू",
            "right": "उजवी बाजू",
            "enter_size": "मोजमाप टाका",
            "save": "गणना सेव्ह करा",
            "saved": "गणना सेव्ह झाली!",
            "fill_all": "कृपया चारही बाजूंचे मोजमाप टाका.",
        }

    return {
        "language": "en",
        "app_name": "Window Glass Calculator",
        "subtitle": "Window Measurement Calculator",
        "measurement": "Window Measurement",
        "width": "Width",
        "height": "Height",
        "enter_width": "Enter Width",
        "enter_height": "Enter Height",
        "calculate": "Calculate",
        "result": "Calculation Result",
        "bearing": "Bearing Patti",
        "handle": "Handle Interlock",
        "glass": "Glass",
        "glass_bearing": "Glass Bearing Patti",
        "glass_handle": "Glass Handle Interlock",
        "new_calculation": "New Calculation",
        "history": "Calculation History",
        "menu": "Menu",
        "change_language": "Change Language",
        "date": "Date",
        "time": "Time",
        "no_history": "No calculation history available.",
        "search_placeholder": "Search measurement or date...",
        "search_button": "Search",
        "back": "Back to Calculator",
        "error": "Please enter valid measurement.",
        "top": "Top Side",
        "bottom": "Bottom Side",
        "left": "Left Side",
        "right": "Right Side",
        "enter_size": "Enter Size",
        "save": "Save Calculation",
        "saved": "Calculation saved!",
        "fill_all": "Please enter measurements for all four sides.",
    }


def language_selection(request):
    return render(request, "language.html")


def set_language(request):
    if request.method == "POST":
        language = request.POST.get("language", "en")

        if language in ["mr", "en"]:
            request.session["language"] = language

    return redirect("calculator")


def calculator(request):
    if not request.session.get("language"):
        return redirect("language_selection")

    ui = get_ui(request)

    # एका बाजूचा निकाल लगेच मिळवण्यासाठी AJAX request
    if request.method == "POST" and request.POST.get("action") == "calculate_side":
        side = request.POST.get("side", "")
        value = request.POST.get("value", "").strip()

        if not value:
            return JsonResponse({"error": ui["error"]}, status=400)

        try:
            if side in ["top", "bottom"]:
                result = bearing_patti(value)
                glass_result = glass_bearing(value)
            elif side in ["left", "right"]:
                result = handle_interlock(value)
                glass_result = glass_handle(value)
            else:
                return JsonResponse({"error": ui["error"]}, status=400)

            return JsonResponse({
                "result": result,
                "glass_result": glass_result,
            })

        except (ValueError, TypeError, ZeroDivisionError):
            return JsonResponse({"error": ui["error"]}, status=400)

    # चारही बाजूंची गणना History मध्ये सेव्ह करणे
    if request.method == "POST" and request.POST.get("action") == "save_calculation":
        top_size = request.POST.get("top_size", "").strip()
        bottom_size = request.POST.get("bottom_size", "").strip()
        left_size = request.POST.get("left_size", "").strip()
        right_size = request.POST.get("right_size", "").strip()

        if not all([top_size, bottom_size, left_size, right_size]):
            return render(request, "calculator.html", {
                "ui": ui,
                "error": ui["fill_all"],
            })

        try:
            top_result = bearing_patti(top_size)
            bottom_result = bearing_patti(bottom_size)
            left_result = handle_interlock(left_size)
            right_result = handle_interlock(right_size)

            top_glass = glass_bearing(top_size)
            left_glass = glass_handle(left_size)

            CalculationHistory.objects.create(
                width=top_size,
                height=left_size,
                bearing_patti=top_result,
                handle_interlock=left_result,
                glass_bearing_patti=top_glass,
                glass_handle_interlock=left_glass,
                top_size=top_size,
                bottom_size=bottom_size,
                left_size=left_size,
                right_size=right_size,
                top_result=top_result,
                bottom_result=bottom_result,
                left_result=left_result,
                right_result=right_result,
            )

            return render(request, "calculator.html", {
                "ui": ui,
                "saved_message": ui["saved"],
            })

        except (ValueError, TypeError, ZeroDivisionError):
            return render(request, "calculator.html", {
                "ui": ui,
                "error": ui["error"],
            })

    return render(request, "calculator.html", {"ui": ui})


def calculation_history(request):
    if not request.session.get("language"):
        return redirect("language_selection")

    ui = get_ui(request)
    history = CalculationHistory.objects.all()
    search_query = request.GET.get("q", "").strip()

    if search_query:
        history = history.filter(
            Q(width__icontains=search_query)
            | Q(height__icontains=search_query)
            | Q(bearing_patti__icontains=search_query)
            | Q(handle_interlock__icontains=search_query)
            | Q(glass_bearing_patti__icontains=search_query)
            | Q(glass_handle_interlock__icontains=search_query)
            | Q(top_size__icontains=search_query)
            | Q(bottom_size__icontains=search_query)
            | Q(left_size__icontains=search_query)
            | Q(right_size__icontains=search_query)
            | Q(top_result__icontains=search_query)
            | Q(bottom_result__icontains=search_query)
            | Q(left_result__icontains=search_query)
            | Q(right_result__icontains=search_query)
            | Q(created_at__date__icontains=search_query)
        )

    return render(request, "history.html", {
        "history": history,
        "ui": ui,
        "search_query": search_query,
    })
