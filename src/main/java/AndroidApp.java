import io.appium.java_client.AppiumDriver;
import io.appium.java_client.MobileBy;
import io.appium.java_client.MobileElement;
import io.appium.java_client.android.AndroidElement;
import org.openqa.selenium.remote.DesiredCapabilities;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;
import org.testng.annotations.Test;

import java.net.URL;
import java.util.HashMap;
import java.util.List;

public class AndroidApp {

    String userName = System.getenv("LT_USERNAME") == null ? "username" : System.getenv("LT_USERNAME"); //Add username here
    String accessKey = System.getenv("LT_ACCESS_KEY") == null ? "accessKey" : System.getenv("LT_ACCESS_KEY"); //Add accessKey here
    String app_id = System.getenv("LT_APP_ID") == null ? "lt://proverbial-android" : System.getenv("LT_APP_ID");      //Enter your LambdaTest App ID at the place of lt://proverbial-android
    String grid_url = System.getenv("LT_GRID_URL") == null ? "mobile-hub.lambdatest.com" : System.getenv("LT_GRID_URL");

    AppiumDriver driver;

    @Test
    @org.testng.annotations.Parameters(value = {"device", "version", "platform"})
    public void AndroidApp1(String device, String version, String platform) {
        try {
            DesiredCapabilities capabilities = new DesiredCapabilities();
            HashMap<String, Object> ltOptions = new HashMap<String, Object>();
            ltOptions.put("w3c", true);
            ltOptions.put("platformName", platform);
            ltOptions.put("deviceName", device);
            ltOptions.put("platformVersion", version);
            ltOptions.put("app", "app_id");
            ltOptions.put("network", true);
            ltOptions.put("tunnel", true);
            HashMap<String, Object> networkLogsOptions = new HashMap<String, Object>();
            networkLogsOptions.put("captureContent", true);       // include response bodies
            ltOptions.put("networkLogsOptions", networkLogsOptions);
            ltOptions.put("isRealMobile", true);
            capabilities.setCapability("lt:options", ltOptions);


            String hub = "https://" + userName + ":" + accessKey + "@" + grid_url + "/wd/hub";

            driver = new AppiumDriver(new URL(hub), capabilities);

            MobileElement endpointUrl = (MobileElement) driver.findElementById("com.lambdatest.mitmdemo:id/urlInput");
            endpointUrl.sendKeys("http://localhost.lambdatest.com:5000/status");


            MobileElement fetchBtn = (MobileElement) driver.findElementById("com.lambdatest.mitmdemo:id/fetchButton");
            fetchBtn.click();


            driver.quit();

        } catch (Exception e) {
            e.printStackTrace();
        }

    }
}
