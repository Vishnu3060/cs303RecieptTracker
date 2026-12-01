/*
    Desc: This is a test file in a test folder to play 
        with the functionalities of openCV

    Author: Vishnu Channagiri, with help from ChatGPT. No code generated fully by AI. AI used for getting syntax and troubleshooting

*/

#include <opencv2/opencv.hpp>
#include <rapidocrlite/rapidocrlite.hpp>

#include <iostream>
#include <vector>
#include <algorithm>

//using namespace std;
//using namespace cv;

void displayImages(std::vector<cv::Mat>& imagesVec){
    if (imagesVec.empty()){
        std::cout << "No images passed into vector" << std::endl;
        return;
    }

    int currentImage = 0;

    cv::namedWindow("Image Viewer", cv::WINDOW_NORMAL);
    cv::resizeWindow("Image Viewer", 800, 600);

    while (true)
    {
        // Display the current image
        cv::imshow("Image Viewer", imagesVec[currentImage]);

        // Wait for keyboard input
        int key = cv::waitKey(0);

        // Right arrow: next image
        if (key == 83 || key == 2555904)
        {
            currentImage = (currentImage + 1) % imagesVec.size();
        }

        // Left arrow: previous image
        else if (key == 81 || key == 2424832)
        {
            currentImage = (currentImage - 1 + imagesVec.size()) % imagesVec.size();
        }

        // Escape: exit viewer
        else if (key == 27)
        {
            break;
        }
    }

    cv::destroyWindow("Image Viewer");
}


int main(){
    // ----------------------- OCR model paths -----------------------


    std::cout << "OpenCV version: " << CV_VERSION << std::endl;

    // ----------------------- Load original image -----------------------
    cv::Mat img = cv::imread("../sampleReciept.jpg");

    if (img.empty()) {
        std::cerr << "Error: Could not find or open image" << std::endl;
        return -1;
    }


    // ----------------------- Grayscale conversion -----------------------
    cv::Mat grey;
    cv::cvtColor(img, grey, cv::COLOR_BGR2GRAY);


    // ----------------------- Gaussian blur -----------------------
    cv::Mat blurred;
    cv::GaussianBlur(grey, blurred, cv::Size(5, 5), 0);


    // ----------------------- Edge detection -----------------------
    cv::Mat edges;
    cv::Canny(blurred, edges, 50, 150);


    // ----------------------- Morphological closing -----------------------
    cv::Mat closedEdges;

    cv::Mat kernel = cv::getStructuringElement(
        cv::MORPH_RECT,
        cv::Size(5, 5)
    );

    cv::morphologyEx(
        edges,
        closedEdges,
        cv::MORPH_CLOSE,
        kernel
    );


    // ----------------------- Contour detection -----------------------
    std::vector<std::vector<cv::Point>> contours;
    std::vector<cv::Vec4i> hierarchy;

    cv::findContours(
        closedEdges,
        contours,
        cv::RETR_EXTERNAL,
        cv::CHAIN_APPROX_SIMPLE
    );

    std::cout << "External contours found: "
              << contours.size() << std::endl;


    // ----------------------- Filter contours (bounding box area) -----------------------
    std::vector<std::vector<cv::Point>> filteredContours;

    double minArea = img.rows * img.cols * 0.001;

    for (const auto& contour : contours)
    {
        cv::Rect boundingBox = cv::boundingRect(contour);

        double boxArea = boundingBox.area();

        if (boxArea > minArea)
        {
            filteredContours.push_back(contour);
        }
    }

    std::cout << "Contours after filtering: "
              << filteredContours.size() << std::endl;


    // ----------------------- Draw all external contours -----------------------
    cv::Mat contourImage = img.clone();

    cv::drawContours(
        contourImage,
        contours,
        -1,
        cv::Scalar(0, 255, 0),
        8
    );


    // ----------------------- Draw filtered contours -----------------------
    cv::Mat contourImageFiltered = img.clone();

    cv::drawContours(
        contourImageFiltered,
        filteredContours,
        -1,
        cv::Scalar(0, 255, 0),
        8
    );


// ----------------------- Find receipt quadrilateral -----------------------
    std::vector<cv::Point> receiptCorners;
    double largestArea = 0;

    for (const auto& contour : filteredContours)
    {
        std::vector<cv::Point> approx;

        double perimeter = cv::arcLength(contour, true);

        cv::approxPolyDP(
            contour,
            approx,
            0.02 * perimeter,
            true
        );

        // Only consider quadrilaterals
        if (approx.size() == 4)
        {
            double area = cv::contourArea(approx);

            // Keep the largest quadrilateral
            if (area > largestArea)
            {
                largestArea = area;
                receiptCorners = approx;
            }
        }
    }
    // ----------------------- Order receipt corners -----------------------
    std::vector<cv::Point2f> srcPoints;

    for (const auto& point : receiptCorners)
    {
        srcPoints.push_back(cv::Point2f(point.x, point.y));
    }

    // Sort points by vertical position (y)
    std::sort(
        srcPoints.begin(),
        srcPoints.end(),
        [](const cv::Point2f& a, const cv::Point2f& b)
        {
            return a.y < b.y;
        }
    );

    // Top two points
    cv::Point2f topLeft = srcPoints[0];
    cv::Point2f topRight = srcPoints[1];

    // Bottom two points
    cv::Point2f bottomLeft = srcPoints[2];
    cv::Point2f bottomRight = srcPoints[3];

    // Sort each pair by horizontal position (x)
    if (topLeft.x > topRight.x)
    {
        std::swap(topLeft, topRight);
    }

    if (bottomLeft.x > bottomRight.x)
    {
        std::swap(bottomLeft, bottomRight);
    }

    // Final ordered points
    srcPoints = {
        topLeft,
        topRight,
        bottomRight,
        bottomLeft
    };


    // ----------------------- Draw receipt polygon -----------------------
    cv::Mat approxImage = img.clone();

    cv::polylines(
        approxImage,
        receiptCorners,
        true,
        cv::Scalar(0, 0, 255),
        3
    );

    // Draw vertex markers
    for (const auto& point : receiptCorners)
    {
        cv::circle(
            approxImage,
            point,
            8,
            cv::Scalar(0, 255, 0),
            -1
        );
    }


    // ----------------------- Perspective transformation -----------------------

    //calculate width of transformed receipt
    double widthTop = cv::norm(srcPoints[0] - srcPoints[1]);
    double widthBottom = cv::norm(srcPoints[3] - srcPoints[2]);

    int receiptWidth = static_cast<int>(
        std::max(widthTop, widthBottom)
    );


    //alculate height of transformed receipt
    double heightLeft = cv::norm(srcPoints[0] - srcPoints[3]);
    double heightRight = cv::norm(srcPoints[1] - srcPoints[2]);

    int receiptHeight = static_cast<int>(
        std::max(heightLeft, heightRight)
    );


    // Destination points: rectangular receipt
    std::vector<cv::Point2f> dstPoints = {
        cv::Point2f(0, 0),
        cv::Point2f(receiptWidth - 1, 0),
        cv::Point2f(receiptWidth - 1, receiptHeight - 1),
        cv::Point2f(0, receiptHeight - 1)
    };


    // Calculate transformation matrix
    cv::Mat transformMatrix = cv::getPerspectiveTransform(
        srcPoints,
        dstPoints
    );


    // Apply perspective transformation
    cv::Mat warpedReceipt;

    cv::warpPerspective(
        img,
        warpedReceipt,
        transformMatrix,
        cv::Size(receiptWidth, receiptHeight)
    );


    // ----------------------- Create image buffer -----------------------
    std::vector<cv::Mat> imgBuffer;

    imgBuffer.push_back(img);
    imgBuffer.push_back(grey);
    imgBuffer.push_back(blurred);
    imgBuffer.push_back(edges);
    imgBuffer.push_back(closedEdges);
    imgBuffer.push_back(contourImage);
    imgBuffer.push_back(contourImageFiltered);
    imgBuffer.push_back(approxImage);
    imgBuffer.push_back(warpedReceipt);


    // ----------------------- Display images -----------------------
    displayImages(imgBuffer);
    


    //————————————————————————————————————————————————————— OCR —————————————————————————————————————————————————————

    std::string detModel = "../models/PP-OCRv6_det_tiny.onnx";
    std::string recModel = "../models/PP-OCRv6_rec_tiny.onnx";
    std::string dictPath = "../models/ppocrv6_tiny_dict.txt";

    // ----------------------- Initialize OCR -----------------------
    rpocr::Options options;
    options.backend = rpocr::Backend::cpu_only;

    rpocr::OCR ocr(detModel, recModel, dictPath, options);

    //convert reciept to rgb

    cv::Mat rgbReceipt;
    cv::cvtColor(warpedReceipt, rgbReceipt, cv::COLOR_BGR2RGB);

    //create rapidocr image --------------------------------
    rpocr::Image ocrImage;

    ocrImage.width = rgbReceipt.cols;
    ocrImage.height = rgbReceipt.rows;

    ocrImage.rgb.assign(
        rgbReceipt.data,
        rgbReceipt.data + rgbReceipt.total() * rgbReceipt.channels()
    );




    // ----------------------- Run OCR -----------------------
    std::vector<rpocr::Result> results = ocr.Recognize(ocrImage);

    // ----------------------- Print OCR results -----------------------
    std::cout << "\n========== OCR RESULTS ==========\n";

    for (const auto& result : results)
    {
        std::cout << result.text
                << "  (Confidence: " << result.confidence << ")"
                << std::endl;
    }

    std::cout << "================================\n";



    return 0;
}