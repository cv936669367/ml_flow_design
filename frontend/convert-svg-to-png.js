const sharp = require('sharp');
const fs = require('fs');
const path = require('path');

async function convertSvgToPng() {
  try {
    const svgPath = path.join(__dirname, 'src/assets/logo.svg');
    const pngPath = path.join(__dirname, 'src/assets/logo.png');
    
    // 检查SVG文件是否存在
    if (!fs.existsSync(svgPath)) {
      console.error('SVG文件不存在:', svgPath);
      return;
    }
    
    console.log('开始转换SVG到PNG...');
    console.log('输入文件:', svgPath);
    console.log('输出文件:', pngPath);
    
    // 读取SVG文件
    const svgBuffer = fs.readFileSync(svgPath);
    
    // 转换为PNG，生成多种尺寸
    const sizes = [16, 32, 64, 128, 256, 512];
    
    for (const size of sizes) {
      const outputPath = path.join(__dirname, `src/assets/logo-${size}.png`);
      
      await sharp(svgBuffer)
        .resize(size, size)
        .png()
        .toFile(outputPath);
        
      console.log(`✓ 生成 ${size}x${size} PNG: ${outputPath}`);
    }
    
    // 生成默认的logo.png (256x256)
    await sharp(svgBuffer)
      .resize(256, 256)
      .png()
      .toFile(pngPath);
      
    console.log(`✓ 生成默认logo.png: ${pngPath}`);
    
    // 同时在public目录生成一份
    const publicPngPath = path.join(__dirname, 'public/logo.png');
    await sharp(svgBuffer)
      .resize(256, 256)
      .png()
      .toFile(publicPngPath);
      
    console.log(`✓ 生成public/logo.png: ${publicPngPath}`);
    
    console.log('\n🎉 SVG转PNG完成！');
    console.log('生成的文件:');
    sizes.forEach(size => {
      console.log(`  - logo-${size}.png (${size}x${size})`);
    });
    console.log('  - logo.png (256x256, 默认)');
    console.log('  - public/logo.png (256x256, 用于网页)');
    
  } catch (error) {
    console.error('转换失败:', error);
  }
}

// 运行转换
convertSvgToPng();