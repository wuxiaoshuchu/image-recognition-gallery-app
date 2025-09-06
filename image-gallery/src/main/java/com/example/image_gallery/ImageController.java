package com.example.image_gallery;

import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import java.io.IOException;
import java.util.Base64;
import java.util.List;

@Controller
public class ImageController {

    @GetMapping("/")
    public String index() {
        return "index";
    }

    @PostMapping("/upload")
    public String handleImageUpload(@RequestParam("imageFile") MultipartFile imageFile, Model model) {

        // 检查文件是否为空
        if (imageFile.isEmpty()) {
            model.addAttribute("error_message", "上传失败，请选择一个文件。");
            return "index";
        }

        RestTemplate restTemplate = new RestTemplate();
        String pythonApiUrl = "http://127.0.0.1:5000/analyze-image";

        // 这是处理文件转发的关键部分
        try {
            // 1. 设置请求头为 multipart/form-data
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.MULTIPART_FORM_DATA);

            // 2. 构建请求体
            MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
            // Spring需要我们把文件包装成ByteArrayResource才能发送
            // 注意'image'这个名字，必须和Python API里 request.files['image'] 的名字一致
            body.add("image", new org.springframework.core.io.ByteArrayResource(imageFile.getBytes()) {
                @Override
                public String getFilename() {
                    return imageFile.getOriginalFilename();
                }
            });

            // 3. 将请求头和请求体打包
            HttpEntity<MultiValueMap<String, Object>> requestEntity = new HttpEntity<>(body, headers);

            // 4. 发送POST请求
            @SuppressWarnings("unchecked")
            java.util.Map<String, List<String>> response = restTemplate.postForObject(pythonApiUrl, requestEntity, java.util.Map.class);

            // 5. 处理返回结果和图片显示
            if (response != null && response.containsKey("labels")) {
                // 将图片转换为Base64字符串
                String base64Image = Base64.getEncoder().encodeToString(imageFile.getBytes());
                // 在Java后端提前拼接好完整的Data URI
                String imageDataUri = "data:image/jpeg;base64," + base64Image;
                // 将完整的URI传递给前端
                model.addAttribute("image_data_uri", imageDataUri);
                model.addAttribute("labels", response.get("labels"));
            } else {
                model.addAttribute("error_message", "AI服务返回了无效的结果。");
            }

        } catch (IOException e) {
            model.addAttribute("error_message", "读取文件失败: " + e.getMessage());
        } catch (Exception e) {
            model.addAttribute("error_message", "调用AI服务时出错: " + e.getMessage());
        }

        return "index";
    }
}